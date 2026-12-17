from datetime import datetime, date

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Date,
    DateTime,
    ForeignKey,
    Numeric,
    JSON,
)

from app.database.database import Base


class UserDB(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class SourceDB(Base):
    __tablename__ = "sources"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    source_type = Column(String, nullable=False)
    title = Column(String, nullable=True)
    content = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)


class ActionDB(Base):
    __tablename__ = "actions"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    source_id = Column(Integer, ForeignKey("sources.id"), nullable=True)

    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)

    action_type = Column(String, nullable=False, default="task")

    deadline = Column(Date, nullable=True)

    priority = Column(String, nullable=False, default="medium")
    status = Column(String, nullable=False, default="pending")

    created_at = Column(DateTime, default=datetime.utcnow)


class EventDB(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    source_id = Column(Integer, ForeignKey("sources.id"), nullable=True)

    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)

    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=True)

    location = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)


class PaymentDB(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    source_id = Column(Integer, ForeignKey("sources.id"), nullable=True)

    title = Column(String, nullable=False)

    amount = Column(Numeric(12, 2), nullable=True)
    currency = Column(String, default="INR")

    due_date = Column(Date, nullable=True)

    status = Column(String, default="pending")

    created_at = Column(DateTime, default=datetime.utcnow)


class ReminderDB(Base):
    __tablename__ = "reminders"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    title = Column(String, nullable=False)
    reminder_time = Column(DateTime, nullable=False)

    status = Column(String, default="pending")

    created_at = Column(DateTime, default=datetime.utcnow)


class ActionLinkDB(Base):
    __tablename__ = "action_links"

    id = Column(Integer, primary_key=True, index=True)

    source_action_id = Column(
        Integer,
        ForeignKey("actions.id"),
        nullable=False
    )

    target_action_id = Column(
        Integer,
        ForeignKey("actions.id"),
        nullable=False
    )

    relationship = Column(String, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)

class ProposalDB(Base):
    __tablename__ = "proposals"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    source_id = Column(
        Integer,
        ForeignKey("sources.id"),
        nullable=False
    )

    proposal_type = Column(
        String,
        nullable=False
    )

    payload = Column(
        JSON,
        nullable=False
    )

    confidence = Column(
        Numeric(4, 3),
        nullable=False,
        default=0.5
    )

    status = Column(
        String,
        nullable=False,
        default="pending"
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )