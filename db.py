import os
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Integer, MetaData, String, Table, Text, create_engine, select

url = os.getenv("DATABASE_URL", "sqlite:///chat.db")
# Hosted Postgres URLs need the driver named for SQLAlchemy
for prefix in ("postgres://", "postgresql://"):
    if url.startswith(prefix):
        url = "postgresql+psycopg://" + url[len(prefix):]

engine = create_engine(url, pool_pre_ping=True)
meta = MetaData()
messages = Table(
    "messages", meta,
    Column("id", Integer, primary_key=True),
    Column("session_id", String(64), index=True),
    Column("question", Text),
    Column("answer", Text),
    Column("source", String(10)),  # llm, search or unknown
    Column("created_at", DateTime, default=lambda: datetime.now(timezone.utc)),
)


def init():
    meta.create_all(engine)


def save(session_id, question, answer, source):
    with engine.begin() as con:
        con.execute(messages.insert().values(
            session_id=session_id, question=question, answer=answer, source=source))


def history(session_id, limit=5):
    query = (select(messages.c.question, messages.c.answer)
             .where(messages.c.session_id == session_id)
             .order_by(messages.c.id.desc()).limit(limit))
    with engine.connect() as con:
        return [tuple(row) for row in con.execute(query)][::-1]
