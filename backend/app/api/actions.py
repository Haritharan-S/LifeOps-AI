from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.database.models import (
    ActionDB,
    EventDB,
    PaymentDB,
    ReminderDB,
)


router = APIRouter(
    prefix="/actions",
    tags=["Actions"],
)


# =========================================================
# TASKS
# =========================================================

@router.get("/tasks")
def get_tasks(
    db: Session = Depends(get_db),
):
    return (
        db.query(ActionDB)
        .filter(
            ActionDB.user_id == 1,
            ActionDB.action_type == "task",
        )
        .order_by(ActionDB.deadline.asc())
        .all()
    )


@router.patch("/tasks/{action_id}/complete")
def complete_task(
    action_id: int,
    db: Session = Depends(get_db),
):
    action = (
        db.query(ActionDB)
        .filter(
            ActionDB.id == action_id,
            ActionDB.user_id == 1,
            ActionDB.action_type == "task",
        )
        .first()
    )

    if action is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found.",
        )

    action.status = "completed"

    db.commit()
    db.refresh(action)

    return {
        "message": "Task completed.",
        "action": action,
    }


@router.patch("/tasks/{action_id}/reopen")
def reopen_task(
    action_id: int,
    db: Session = Depends(get_db),
):
    action = (
        db.query(ActionDB)
        .filter(
            ActionDB.id == action_id,
            ActionDB.user_id == 1,
            ActionDB.action_type == "task",
        )
        .first()
    )

    if action is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found.",
        )

    action.status = "pending"

    db.commit()
    db.refresh(action)

    return {
        "message": "Task reopened.",
        "action": action,
    }


# =========================================================
# PAYMENTS
# =========================================================

@router.get("/payments")
def get_payments(
    db: Session = Depends(get_db),
):
    return (
        db.query(PaymentDB)
        .filter(
            PaymentDB.user_id == 1,
        )
        .order_by(PaymentDB.due_date.asc())
        .all()
    )


@router.patch("/payments/{payment_id}/complete")
def complete_payment(
    payment_id: int,
    db: Session = Depends(get_db),
):
    payment = (
        db.query(PaymentDB)
        .filter(
            PaymentDB.id == payment_id,
            PaymentDB.user_id == 1,
        )
        .first()
    )

    if payment is None:
        raise HTTPException(
            status_code=404,
            detail="Payment not found.",
        )

    payment.status = "paid"

    db.commit()
    db.refresh(payment)

    return {
        "message": "Payment marked as paid.",
        "payment": payment,
    }


# =========================================================
# EVENTS
# =========================================================

@router.get("/events")
def get_events(
    db: Session = Depends(get_db),
):
    return (
        db.query(EventDB)
        .filter(
            EventDB.user_id == 1,
        )
        .order_by(EventDB.start_time.asc())
        .all()
    )


# =========================================================
# REMINDERS
# =========================================================

@router.get("/reminders")
def get_reminders(
    db: Session = Depends(get_db),
):
    return (
        db.query(ReminderDB)
        .filter(
            ReminderDB.user_id == 1,
        )
        .order_by(
            ReminderDB.reminder_time.asc()
        )
        .all()
    )


@router.patch("/reminders/{reminder_id}/complete")
def complete_reminder(
    reminder_id: int,
    db: Session = Depends(get_db),
):
    reminder = (
        db.query(ReminderDB)
        .filter(
            ReminderDB.id == reminder_id,
            ReminderDB.user_id == 1,
        )
        .first()
    )

    if reminder is None:
        raise HTTPException(
            status_code=404,
            detail="Reminder not found.",
        )

    reminder.status = "completed"

    db.commit()
    db.refresh(reminder)

    return {
        "message": "Reminder completed.",
        "reminder": reminder,
    }


@router.patch("/reminders/{reminder_id}/reopen")
def reopen_reminder(
    reminder_id: int,
    db: Session = Depends(get_db),
):
    reminder = (
        db.query(ReminderDB)
        .filter(
            ReminderDB.id == reminder_id,
            ReminderDB.user_id == 1,
        )
        .first()
    )

    if reminder is None:
        raise HTTPException(
            status_code=404,
            detail="Reminder not found.",
        )

    reminder.status = "pending"

    db.commit()
    db.refresh(reminder)

    return {
        "message": "Reminder reopened.",
        "reminder": reminder,
    }


# =========================================================
# APPROVE ACTION
# =========================================================

@router.post("/approve")
def approve_action(
    request: dict,
    db: Session = Depends(get_db),
):
    action_type = request.get("type")

    if action_type not in {
        "task",
        "event",
        "payment",
        "reminder",
    }:
        raise HTTPException(
            status_code=400,
            detail="Invalid action type.",
        )

    if action_type == "task":

        action = ActionDB(
            user_id=1,
            source_id=request.get("source_id"),
            title=request.get("title"),
            description=request.get(
                "description"
            ),
            action_type="task",
            deadline=request.get("deadline"),
            priority=request.get(
                "priority",
                "medium",
            ),
            status="pending",
        )

    elif action_type == "payment":

        action = PaymentDB(
            user_id=1,
            source_id=request.get("source_id"),
            title=request.get("title"),
            amount=request.get("amount"),
            currency=request.get(
                "currency",
                "INR",
            ),
            due_date=request.get("deadline"),
            status="pending",
        )

    elif action_type == "event":

        start_time = request.get(
            "start_time"
        )

        if start_time is None:
            raise HTTPException(
                status_code=400,
                detail="Event requires start_time.",
            )

        action = EventDB(
            user_id=1,
            source_id=request.get("source_id"),
            title=request.get("title"),
            description=request.get(
                "description"
            ),
            start_time=start_time,
            end_time=request.get(
                "end_time"
            ),
            location=request.get(
                "location"
            ),
        )

    else:

        reminder_time = request.get(
            "start_time"
        )

        if reminder_time is None:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Reminder requires "
                    "start_time."
                ),
            )

        action = ReminderDB(
            user_id=1,
            title=request.get("title"),
            reminder_time=reminder_time,
            status="pending",
        )

    db.add(action)
    db.commit()
    db.refresh(action)

    return action