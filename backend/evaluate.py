"""Evaluate 20 documented messages; --live invokes Qwen. Default uses labels + mocked draft choice.
Uses ephemeral SQLite; never sends external messages. Live report includes all failed classifications."""
import argparse,json
from pathlib import Path
from app.config import Settings
from app.db import database
from app.schemas import Inbound,Classification,DraftChoice
from app.workflow import Workflow
from app import llm
CASES=Path(__file__).parent/"data"/"evaluation.json"
FIELDS=("language","intent","sentiment","urgency","topic","sensitive")
def evaluate(live=False):
    cases=json.loads(CASES.read_text(encoding="utf-8"))
    by_text={c["text"]:c["expected"] for c in cases}
    def classifier(text,_):return Classification.model_validate(by_text[text]),{"provider":"labeled fixture; NOT AI inference"}
    def drafter(text,c,entries,_):
        return DraftChoice(can_answer=c.topic!="billing",source_ids=[entries[0]["id"]] if entries else [],opening="neutral",closing="offer_help"),{"provider":"fixture draft choice"}
    s=Settings(database_url="sqlite://")
    engine,db=database(s.database_url)
    wf=Workflow(db,s,llm.classify if live else classifier,llm.choose_draft if live else drafter)
    rows=[]
    for case in cases:
        p=Inbound.model_validate({k:case[k] for k in ("event_id","customer_id","channel","text")})
        r=wf.receive(p)["message"];actual=r["classification"]
        checks={f:actual is not None and actual[f]==case["expected"][f] for f in FIELDS}
        rows.append(dict(event_id=p.event_id,text=p.text,expected=case["expected"],actual=actual,correct=checks,all_fields_correct=all(checks.values()),status=r["status"],reason=r["reason"],draft=r["draft"],evidence_ids=[a["id"] for a in r["evidence"]],usage=r["usage"]))
        if live:print(p.event_id,r["status"],actual and actual["intent"],flush=True)
    engine.dispose()
    return dict(mode="actual local Qwen classification and draft selection" if live else "labeled classifier + fixture draft choice; NOT AI accuracy",count=len(rows),field_accuracy={f:sum(r["correct"][f] for r in rows)/len(rows) for f in FIELDS},exact_accuracy=sum(r["all_fields_correct"] for r in rows)/len(rows),classified=sum(r["actual"] is not None for r in rows),status_counts={s:sum(r["status"]==s for r in rows) for s in sorted({r["status"] for r in rows})},rows=rows)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--live",action="store_true");p.add_argument("--output",default="evaluation-live.json");args=p.parse_args();report=evaluate(args.live);Path(args.output).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8");print(json.dumps({k:v for k,v in report.items() if k!="rows"},indent=2))
