from datetime import datetime,timezone
from sqlalchemy import String,Text,JSON,Integer,ForeignKey,UniqueConstraint
from sqlalchemy.orm import DeclarativeBase,Mapped,mapped_column
def stamp():return datetime.now(timezone.utc).isoformat()
class Base(DeclarativeBase):pass
class Message(Base):
    __tablename__="messages"
    __table_args__=(UniqueConstraint("channel","event_id",name="uq_inbound_event"),)
    id:Mapped[str]=mapped_column(String(36),primary_key=True)
    event_id:Mapped[str]=mapped_column(String(100))
    customer_id:Mapped[str]=mapped_column(String(60),index=True)
    channel:Mapped[str]=mapped_column(String(20))
    text:Mapped[str]=mapped_column(Text)
    status:Mapped[str]=mapped_column(String(30),index=True)
    stage:Mapped[str]=mapped_column(String(30))
    assignee:Mapped[str]=mapped_column(String(20),default="Support")
    classification:Mapped[dict|None]=mapped_column(JSON,nullable=True)
    evidence:Mapped[list]=mapped_column(JSON,default=list)
    draft:Mapped[str|None]=mapped_column(Text,nullable=True)
    reason:Mapped[str|None]=mapped_column(Text,nullable=True)
    usage:Mapped[list]=mapped_column(JSON,default=list)
    attempts:Mapped[int]=mapped_column(Integer,default=0)
    created_at:Mapped[str]=mapped_column(String(40),default=stamp)
    updated_at:Mapped[str]=mapped_column(String(40),default=stamp)
class Lead(Base):
    __tablename__="leads"
    customer_id:Mapped[str]=mapped_column(String(60),primary_key=True)
    status:Mapped[str]=mapped_column(String(20),default="new")
    assignee:Mapped[str]=mapped_column(String(20),default="Sales")
    follow_up_at:Mapped[str|None]=mapped_column(String(40),nullable=True)
    updated_at:Mapped[str]=mapped_column(String(40),default=stamp)
class Audit(Base):
    __tablename__="audit"
    id:Mapped[int]=mapped_column(Integer,primary_key=True,autoincrement=True)
    message_id:Mapped[str|None]=mapped_column(ForeignKey("messages.id"),nullable=True,index=True)
    event:Mapped[str]=mapped_column(String(40))
    detail:Mapped[dict]=mapped_column(JSON)
    created_at:Mapped[str]=mapped_column(String(40),default=stamp)
class Outbound(Base):
    __tablename__="outbound"
    message_id:Mapped[str]=mapped_column(ForeignKey("messages.id"),primary_key=True)
    body:Mapped[str]=mapped_column(Text)
    reviewer:Mapped[str]=mapped_column(String(30))
    mode:Mapped[str]=mapped_column(String(20),default="sandbox")
    created_at:Mapped[str]=mapped_column(String(40),default=stamp)
