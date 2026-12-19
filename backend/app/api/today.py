from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

INDIA_TZ = ZoneInfo("Asia/Kolkata")

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.database.models import (
    ActionDB,
    EventDB,
    PaymentDB,
    ReminderDB,
)
from app.services.intelligence_service import (
    build_intelligence,
)


router = APIRouter(
    prefix="/today",
    tags=["Today"],
)


@router.get("/")
def get_today(
    db: Session = Depends(get_db),
):
    now = datetime.now(INDIA_TZ).replace(tzinfo=None)
    today = now.date()
    tomorrow = today + timedelta(days=1)

    # -------------------------------------------------
    # TASKS
    # -------------------------------------------------

    tasks = (
        db.query(ActionDB)
        .filter(
            ActionDB.user_id == 1,
            ActionDB.action_type == "task",
            ActionDB.status == "pending",
        )
        .all()
    )

    # -------------------------------------------------
    # PAYMENTS
    # -------------------------------------------------

    payments = (
        db.query(PaymentDB)
        .filter(
            PaymentDB.user_id == 1,
            PaymentDB.status == "pending",
        )
        .all()
    )

    # -------------------------------------------------
    # EVENTS
    # -------------------------------------------------

    events = (
        db.query(EventDB)
        .filter(
            EventDB.user_id == 1,
            EventDB.start_time >= now,
        )
        .order_by(
            EventDB.start_time.asc()
        )
        .all()
    )

    # -------------------------------------------------
    # REMINDERS
    # -------------------------------------------------

    reminders = (
        db.query(ReminderDB)
        .filter(
            ReminderDB.user_id == 1,
            ReminderDB.status == "pending",
        )
        .all()
    )

    # -------------------------------------------------
    # INTELLIGENCE
    # -------------------------------------------------

    intelligence = build_intelligence(
        tasks=tasks,
        payments=payments,
        events=events,
        reminders=reminders,
    )

    # -------------------------------------------------
    # ORIGINAL TODAY DATA
    #
    # Keep these fields so the existing Flutter
    # application continues to work.
    # -------------------------------------------------

    today_tasks = [
        task
        for task in tasks
        if task.deadline is not None
        and task.deadline <= tomorrow
    ]

    today_payments = [
        payment
        for payment in payments
        if payment.due_date is not None
        and payment.due_date <= tomorrow
    ]

    today_events = [
        event
        for event in events
        if event.start_time is not None
        and event.start_time <= now + timedelta(days=1)
    ]

    today_reminders = [
        reminder
        for reminder in reminders
        if reminder.reminder_time is not None
        and reminder.reminder_time
        <= now + timedelta(days=1)
    ]

    return {
        "date": today,

        # Existing API fields
        "tasks": today_tasks,
        "payments": today_payments,
        "events": today_events,
        "reminders": today_reminders,

        # New intelligence
        "intelligence": intelligence,
    }