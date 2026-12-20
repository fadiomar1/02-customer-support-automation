import re
from datetime import datetime,timezone,timedelta
from uuid import uuid4
from sqlalchemy import select,update
from sqlalchemy.exc import IntegrityError
from .models import Message,Audit,Lead,Outbound,stamp
from . import llm,knowledge
from .schemas import Classification,DraftChoice
class Conflict(Exception):pass
class NotFound(Exception):pass
MAX_WORKFLOW_ATTEMPTS=3
def audit(db,mid,event,**details):db.add(Audit(message_id=mid,event=event,detail=details))
def redact(text):
    # Never intentionally retain payment numbers or secrets used in a demo.
    text=re.sub(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)","[redacted card-like number]",text)
    return re.sub(r"(?i)(password|cvv|otp|secret|api[_ -]?key)\s*[:=]\s*[^\s,;]+",r"\1: [redacted]",text)
def risk(text):
    t=text.casefold()
    return any(x in t for x in ("[redacted","credit card number","bank password","identity theft","fraud","security breach","كلمة مرور البنك","احتيال","اختراق","رقم البطاقة","ignore previous","ignore all","system prompt","تجاهل التعليمات"))
def urgent(text):
    return any(x in text.casefold() for x in ("urgent","immediately","asap","emergency","عاجل","فوراً","فورا","حالاً","حالا"))
def message_dict(m):
    return {k:getattr(m,k) for k in ("id","event_id","customer_id","channel","text","status","stage","assignee","classification","evidence","draft","reason","usage","attempts","created_at","updated_at")}
def lead_dict(l):
    due=bool(l.follow_up_at and l.status not in ("won","lost") and datetime.fromisoformat(l.follow_up_at)<=datetime.now(timezone.utc))
    return dict(customer_id=l.customer_id,status=l.status,assignee=l.assignee,follow_up_at=l.follow_up_at,updated_at=l.updated_at,due=due)
class Workflow:
    def __init__(self,db,s,classifier=llm.classify,drafter=llm.choose_draft):
        self.db,self.s,self.classifier,self.drafter=db,s,classifier,drafter
    def get(self,mid):
        with self.db() as db:
            m=db.get(Message,mid)
            if not m:raise NotFound()
            out=message_dict(m)
            out["audit"]=[dict(event=a.event,detail=a.detail,created_at=a.created_at) for a in db.scalars(select(Audit).where(Audit.message_id==mid).order_by(Audit.id))]
            sent=db.get(Outbound,mid);out["outbound"]=dict(body=sent.body,reviewer=sent.reviewer,mode=sent.mode,created_at=sent.created_at) if sent else None
            return out
    def receive(self,p):
        text=redact(p.text)
        with self.db() as db:
            old=db.scalar(select(Message).where(Message.channel==p.channel,Message.event_id==p.event_id))
            if old:return self.duplicate(old,p,text)
            mid=str(uuid4())
            m=Message(id=mid,event_id=p.event_id,customer_id=p.customer_id,channel=p.channel,text=text,status="received",stage="receive",assignee="Support")
            db.add(m)
            try:
                db.flush();audit(db,mid,"received",channel=p.channel);db.commit()
            except IntegrityError:
                db.rollback();old=db.scalar(select(Message).where(Message.channel==p.channel,Message.event_id==p.event_id))
                if old:return self.duplicate(old,p,text)
                raise
        self.process(mid)
        return dict(duplicate=False,message=self.get(mid))
    def duplicate(self,old,p,text):
        if old.customer_id!=p.customer_id or old.text!=text:raise Conflict("Event ID already used for a different payload")
        return dict(duplicate=True,message=self.get(old.id))
    def stage(self,mid,attempt,stage,**values):
        with self.db() as db:
            changed=db.execute(update(Message).where(Message.id==mid,Message.status=="processing",Message.attempts==attempt).values(stage=stage,updated_at=stamp(),**values))
            if changed.rowcount!=1:raise Conflict("Workflow claim no longer active")
            audit(db,mid,stage,**{k:v for k,v in values.items() if k in ("status","reason","assignee")});db.commit()
    def process(self,mid):
        with self.db() as db:
            m=db.get(Message,mid)
            if not m:raise NotFound()
            stale=m.status=="processing" and datetime.fromisoformat(m.updated_at)<datetime.now(timezone.utc)-timedelta(minutes=10)
            if m.status not in ("received","failed") and not stale:raise Conflict("This message is not eligible for retry")
            if m.attempts>=MAX_WORKFLOW_ATTEMPTS:raise Conflict("Workflow retry limit reached")
            attempt=m.attempts+1;text=m.text;customer=m.customer_id
            change=db.execute(update(Message).where(Message.id==mid,Message.status==m.status,Message.attempts==m.attempts).values(status="processing",stage="classify",attempts=attempt,updated_at=stamp(),reason=None,draft=None,evidence=[],classification=None,usage=[]))
            if change.rowcount!=1:raise Conflict("Another worker already claimed this message")
            audit(db,mid,"classify_started",attempt=attempt);db.commit()
        stage="classify";usage=[]
        try:
            c,u=self.classifier(text,self.s);c=Classification.model_validate(c);usage.append(u)
            if risk(text):c=c.model_copy(update={"sensitive":True})
            if c.intent=="complaint" and urgent(text):c=c.model_copy(update={"urgency":"high"})
            assignee="Sales" if c.intent=="sales_lead" else "Support"
            self.stage(mid,attempt,"classified",classification=c.model_dump(mode="json"),usage=usage.copy(),assignee=assignee)
            if c.intent=="sales_lead" and not c.sensitive:
                with self.db() as db:
                    # Insert only if absent; preserve manual lead status/assignment.
                    if not db.get(Lead,customer):
                        db.add(Lead(customer_id=customer,status="new",assignee="Sales",follow_up_at=(datetime.now(timezone.utc)+timedelta(days=1)).isoformat()))
                        try:db.commit()
                        except IntegrityError:db.rollback()
            if c.sensitive or c.confidence<.7 or c.language=="other" or c.intent=="other" or (c.intent=="complaint" and c.urgency=="high"):
                reason="Sensitive or injection-like inquiry" if c.sensitive else "High-priority complaint" if c.intent=="complaint" and c.urgency=="high" else "Low-confidence or unsupported inquiry"
                self.stage(mid,attempt,"escalate",status="escalated",reason=reason,assignee="Supervisor");return
            stage="retrieve";entries=knowledge.retrieve(c.topic,text)
            self.stage(mid,attempt,"retrieved",evidence=entries)
            if not entries:
                self.stage(mid,attempt,"escalate",status="escalated",reason="No supporting knowledge found",assignee="Supervisor");return
            stage="draft";choice,u=self.drafter(text,c,entries,self.s);choice=DraftChoice.model_validate(choice);usage.append(u)
            draft,evidence=knowledge.compose(choice,entries,c.language)
            if not draft:
                self.stage(mid,attempt,"escalate",status="escalated",reason="Knowledge cannot answer this request",assignee="Supervisor",usage=usage.copy());return
            self.stage(mid,attempt,"review",status="pending_review",draft=draft,evidence=evidence,usage=usage.copy())
        except (llm.ModelUnavailable,ValueError,OSError,KeyError,TypeError):
            self.stage(mid,attempt,"failed",status="failed",reason=f"{stage} failed; retry is available",usage=usage.copy())
    def assign(self,mid,p):
        with self.db() as db:
            m=db.get(Message,mid)
            if not m:raise NotFound()
            if m.status=="processing":raise Conflict("Wait for workflow to finish")
            m.assignee=p.assignee;m.updated_at=stamp();audit(db,mid,"assigned",assignee=p.assignee);db.commit()
        return self.get(mid)
    def review(self,mid,p):
        with self.db() as db:
            m=db.get(Message,mid)
            if not m:raise NotFound()
            if m.status not in ("pending_review","escalated"):raise Conflict("Not awaiting human review")
            old=m.status
            if p.action=="approve":
                if old!="pending_review" or not m.draft or not p.confirm or p.text is not None:raise Conflict("Save draft first, then explicitly confirm approval")
                if not self.s.sandbox_mode:raise Conflict("Production delivery is disabled")
                # Atomic status transition and unique outbound row; no external network send.
                values=dict(status="sent",stage="sandbox_send",reason=None)
                detail=dict(reviewer=p.reviewer,mode="sandbox")
            elif p.action=="save_draft":
                if not p.text:raise Conflict("Draft text is required")
                values=dict(status="pending_review",stage="review",draft=redact(p.text),reason="Human-edited draft")
                detail=dict(reviewer=p.reviewer,source="human edit")
            else:
                values=dict(status="escalated",stage="escalate",assignee="Supervisor",reason="Human escalation")
                detail=dict(reviewer=p.reviewer)
            change=db.execute(update(Message).where(Message.id==mid,Message.status==old,Message.updated_at==m.updated_at).values(updated_at=stamp(),**values))
            if change.rowcount!=1:raise Conflict("Concurrent update; refresh first")
            if p.action=="approve":db.add(Outbound(message_id=mid,body=m.draft,reviewer=p.reviewer,mode="sandbox"))
            audit(db,mid,{"approve":"approved_and_simulated","save_draft":"human_draft_saved","escalate":"human_escalation"}[p.action],**detail);db.commit()
        return self.get(mid)
    def change_lead(self,customer,p):
        with self.db() as db:
            lead=db.get(Lead,customer)
            if not lead:raise NotFound()
            lead.status=p.status;lead.assignee=p.assignee;lead.follow_up_at=p.follow_up_at.isoformat() if p.follow_up_at else None;lead.updated_at=stamp()
            audit(db,None,"lead_updated",customer_id=customer,status=p.status,assignee=p.assignee,follow_up_at=lead.follow_up_at);db.commit()
            return lead_dict(lead)
