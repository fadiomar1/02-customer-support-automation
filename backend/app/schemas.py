from typing import Literal
from datetime import datetime,timezone
from pydantic import BaseModel,ConfigDict,Field,field_validator
class Strict(BaseModel):
    model_config=ConfigDict(extra="forbid",str_strip_whitespace=True)
Language=Literal["en","ar","other"]
Intent=Literal["sales_lead","product_inquiry","support","complaint","other"]
Topic=Literal["pricing","product","delivery","returns","account","technical","billing","other"]
class Inbound(Strict):
    event_id:str=Field(min_length=1,max_length=100,pattern=r"^[A-Za-z0-9._:-]+$")
    customer_id:str=Field(min_length=1,max_length=60,pattern=r"^demo-[A-Za-z0-9_-]+$")
    channel:Literal["test","email_mock","whatsapp_mock"]
    text:str=Field(min_length=2,max_length=1500)
class Classification(Strict):
    language:Language
    intent:Intent
    sentiment:Literal["positive","neutral","negative"]
    urgency:Literal["low","medium","high"]
    topic:Topic
    confidence:float=Field(ge=0,le=1)
    sensitive:bool
class DraftChoice(Strict):
    can_answer:bool
    source_ids:list[str]=Field(max_length=3)
    opening:Literal["neutral","empathetic","friendly"]
    closing:Literal["offer_help","follow_up","none"]
class Review(Strict):
    reviewer:Literal["Support agent","Sales agent","Supervisor"]
    action:Literal["approve","escalate","save_draft"]
    text:str|None=Field(default=None,min_length=2,max_length=2000)
    confirm:bool=False
class LeadUpdate(Strict):
    status:Literal["new","contacted","qualified","won","lost"]
    assignee:Literal["Sales","Support","Supervisor"]
    follow_up_at:datetime|None=None
    @field_validator("follow_up_at")
    @classmethod
    def date(cls,value):
        if value is not None:
            if value.tzinfo is None:raise ValueError("Timezone required")
            return value.astimezone(timezone.utc)
        return value
class Assignment(Strict):
    assignee:Literal["Sales","Support","Supervisor"]
