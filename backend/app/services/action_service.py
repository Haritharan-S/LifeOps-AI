from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.database.models import (
    ActionDB,
    EventDB,
    PaymentDB,
    ReminderDB,
    SourceDB,
)
from app.models.action import ApproveAction


def approve_action(
    action: ApproveAction,
    db: Session,
):
    # Verify that the source belongs to the current user.
    source = db.query(SourceDB).filter(
        SourceDB.id == action.source_id,
        SourceDB.user_id == 1,
    ).first()

    if source is None:
        raise HTTPException(
            status_code=404,
            detail="Source not found"
        )

    if action.type == "task":
        record = ActionDB(
            user_id=1,
            source_id=action.source_id,
            title=action.title,
            description=action.description,
            action_type="task",
            deadline=action.deadline,
            priority=action.priority,
            status="pending",
        )

    elif action.type == "payment":
        record = PaymentDB(
            user_id=1,
            source_id=action.source_id,
            title=action.title,
            amount=action.amount,
            currency=action.currency or "INR",
            due_date=action.deadline,
            status="pending",
        )

    elif action.type == "event":
        if action.start_time is None:
            raise HTTPException(
                status_code=400,
                detail="Event requires start_time"
            )

        record = EventDB(
            user_id=1,
            source_id=action.source_id,
            title=action.title,
            description=action.description,
            start_time=action.start_time,
            end_time=action.end_time,
        )

    elif action.type == "reminder":
        if action.start_time is None:
            raise HTTPException(
                status_code=400,
                detail="Reminder requires start_time"
            )

        record = ReminderDB(
            user_id=1,
            title=action.title,
            reminder_time=action.start_time,
            status="pending",
        )

    else:
        raise HTTPException(
            status_code=400,
            detail="Unsupported action type"
        )

    try:
        db.add(record)
        db.commit()
        db.refresh(record)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to approve action. Please try again.",
        )

    return record