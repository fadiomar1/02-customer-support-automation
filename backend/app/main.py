import secrets
from fastapi import FastAPI,Depends,Header,HTTPException,Query
from fastapi.responses import JSONResponse
from sqlalchemy import select,func
from .config import settings
from .db import database
from .models import Message,Lead,Audit,Outbound
from .schemas import Inbound,Review,LeadUpdate,Assignment
from .workflow import Workflow,Conflict,NotFound,message_dict,lead_dict
from . import knowledge,llm
def create_app(s=None,classifier=llm.classify,drafter=llm.choose_draft):
    s=s or settings
    engine,db=database(s.database_url)
    wf=Workflow(db,s,classifier,drafter)
    app=FastAPI(title="SupportFlow AI",version="1.0.0")
    def auth(authorization:str=Header(default="")):
        if not s.supportflow_token or s.supportflow_token=="replace-with-random-token" or not secrets.compare_digest(authorization,"Bearer "+s.supportflow_token):raise HTTPException(401,"Unauthorized")
    protected=[Depends(auth)]
    @app.exception_handler(Conflict)
    def conflict(_,e):return JSONResponse(status_code=409,content={"detail":str(e)})
    @app.exception_handler(NotFound)
    def missing(_,_e):return JSONResponse(status_code=404,content={"detail":"Not found"})
    @app.get("/health")
    def health():return {"status":"ok","sandbox":s.sandbox_mode}
    @app.post("/webhooks/inbound",dependencies=protected)
    def inbound(p:Inbound):return wf.receive(p)
    @app.get("/messages",dependencies=protected)
    def messages(customer_id:str|None=None,limit:int=Query(100,ge=1,le=300)):
        with db() as session:
            q=select(Message)
            if customer_id:q=q.where(Message.customer_id==customer_id)
            return [message_dict(m) for m in session.scalars(q.order_by(Message.created_at.desc()).limit(limit))]
    @app.get("/messages/{mid}",dependencies=protected)
    def detail(mid:str):return wf.get(mid)
    @app.post("/messages/{mid}/retry",dependencies=protected)
    def retry(mid:str):wf.process(mid);return wf.get(mid)
    @app.post("/messages/{mid}/review",dependencies=protected)
    def review(mid:str,p:Review):return wf.review(mid,p)
    @app.post("/messages/{mid}/assign",dependencies=protected)
    def assign(mid:str,p:Assignment):return wf.assign(mid,p)
    @app.get("/leads",dependencies=protected)
    def leads():
        with db() as session:return [lead_dict(l) for l in session.scalars(select(Lead).order_by(Lead.updated_at.desc()))]
    @app.put("/leads/{customer_id}",dependencies=protected)
    def lead(customer_id:str,p:LeadUpdate):return wf.change_lead(customer_id,p)
    @app.get("/knowledge",dependencies=protected)
    def kb():return knowledge.articles()
    @app.get("/audit",dependencies=protected)
    def audits(limit:int=Query(100,ge=1,le=300)):
        with db() as session:return [dict(id=a.id,message_id=a.message_id,event=a.event,detail=a.detail,created_at=a.created_at) for a in session.scalars(select(Audit).order_by(Audit.id.desc()).limit(limit))]
    @app.get("/metrics",dependencies=protected)
    def metrics():
        with db() as session:
            counts=dict(session.execute(select(Message.status,func.count()).group_by(Message.status)).all())
            msgs=session.scalars(select(Message)).all();leads=session.scalars(select(Lead)).all()
            classified=[m for m in msgs if m.classification];usage=[u for m in msgs for u in m.usage]
            latencies=[u["latency_ms"] for u in usage if isinstance(u.get("latency_ms"),(int,float))]
            return dict(total=len(msgs),statuses=counts,classified=len(classified),leads=len(leads),due=sum(lead_dict(l)["due"] for l in leads),outbound=session.scalar(select(func.count()).select_from(Outbound)),intent_counts={i:sum(m.classification["intent"]==i for m in classified) for i in ("sales_lead","product_inquiry","support","complaint","other")},avg_model_latency_ms=round(sum(latencies)/len(latencies)) if latencies else None,input_tokens=sum(u.get("input_tokens") or 0 for u in usage),output_tokens=sum(u.get("output_tokens") or 0 for u in usage))
    return app
app=create_app()
