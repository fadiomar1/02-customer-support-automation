from sqlalchemy import create_engine,event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from .models import Base
from .config import settings
def database(url):
    opts={"connect_args":{"check_same_thread":False}} if url.startswith("sqlite") else {}
    if url=="sqlite://":opts["poolclass"]=StaticPool
    engine=create_engine(url,**opts)
    if url.startswith("sqlite"):
        @event.listens_for(engine,"connect")
        def sqlite_settings(conn,_):
            cur=conn.cursor();cur.execute("PRAGMA foreign_keys=ON");cur.execute("PRAGMA busy_timeout=5000");cur.close()
    Base.metadata.create_all(engine)
    return engine,sessionmaker(engine,expire_on_commit=False)
