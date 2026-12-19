from datetime import date, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

INDIA_TZ = ZoneInfo("Asia/Kolkata")


def days_until(target_date: date, today: date) -> int:
    return (target_date - today).days


def calculate_urgency(
    due_date: date,
    today: date,
) -> int:
    """
    Calculate urgency from 0 to 100.

    100 = extremely urgent / overdue
    0   = not urgent
    """

    days = days_until(due_date, today)

    if days < 0:
        return 100

    if days == 0:
        return 95

    if days == 1:
        return 85

    if days <= 3:
        return 70

    if days <= 7:
        return 50

    if days <= 14:
        return 30

    return 10


def calculate_priority_score(
    urgency: int,
    priority: str = "medium",
) -> int:
    """
    Combine urgency with user/AI priority.
    """

    priority_bonus = {
        "low": 0,
        "medium": 10,
        "high": 20,
    }

    score = urgency + priority_bonus.get(
        priority.lower(),
        10,
    )

    return min(score, 100)


def classify_deadline(
    due_date: date,
    today: date,
) -> str:
    days = days_until(due_date, today)

    if days < 0:
        return "overdue"

    if days == 0:
        return "today"

    if days == 1:
        return "tomorrow"

    if days <= 7:
        return "this_week"

    return "upcoming"


def analyze_task(
    task: Any,
    today: date,
) -> dict:
    deadline = task.deadline

    priority = getattr(
        task,
        "priority",
        "medium",
    ) or "medium"

    urgency = calculate_urgency(
        deadline,
        today,
    )

    score = calculate_priority_score(
        urgency,
        priority,
    )

    classification = classify_deadline(
        deadline,
        today,
    )

    return {
        "id": task.id,
        "type": "task",
        "title": task.title,
        "description": task.description,
        "deadline": deadline,
        "status": task.status,
        "priority": priority,
        "urgency": urgency,
        "priority_score": score,
        "classification": classification,
    }


def analyze_payment(
    payment: Any,
    today: date,
) -> dict:
    due_date = payment.due_date

    urgency = calculate_urgency(
        due_date,
        today,
    )

    # Payments are inherently important.
    score = min(
        urgency + 20,
        100,
    )

    classification = classify_deadline(
        due_date,
        today,
    )

    return {
        "id": payment.id,
        "type": "payment",
        "title": payment.title,
        "description": None,
        "deadline": due_date,
        "amount": str(payment.amount)
        if payment.amount is not None
        else None,
        "currency": payment.currency,
        "status": payment.status,
        "priority": "high",
        "urgency": urgency,
        "priority_score": score,
        "classification": classification,
    }


def analyze_event(
    event: Any,
    now: datetime,
) -> dict:
    start_time = event.start_time

    if start_time < now:
        urgency = 100
        classification = "overdue"
    else:
        difference = start_time - now
        hours = difference.total_seconds() / 3600

        if hours <= 1:
            urgency = 95
        elif hours <= 3:
            urgency = 85
        elif hours <= 6:
            urgency = 70
        elif hours <= 24:
            urgency = 50
        else:
            urgency = 20

        if start_time.date() == now.date():
            classification = "today"
        elif start_time.date() == now.date() + timedelta(days=1):
            classification = "tomorrow"
        else:
            classification = "upcoming"

    score = min(
        urgency + 10,
        100,
    )

    return {
        "id": event.id,
        "type": "event",
        "title": event.title,
        "description": event.description,
        "start_time": start_time,
        "end_time": event.end_time,
        "location": event.location,
        "status": "scheduled",
        "priority": "high",
        "urgency": urgency,
        "priority_score": score,
        "classification": classification,
    }


def analyze_reminder(
    reminder: Any,
    now: datetime,
) -> dict:
    reminder_time = reminder.reminder_time

    if reminder_time < now:
        urgency = 100
        classification = "overdue"
    else:
        difference = reminder_time - now
        hours = difference.total_seconds() / 3600

        if hours <= 1:
            urgency = 95
        elif hours <= 3:
            urgency = 80
        elif hours <= 24:
            urgency = 50
        else:
            urgency = 20

        if reminder_time.date() == now.date():
            classification = "today"
        elif reminder_time.date() == now.date() + timedelta(days=1):
            classification = "tomorrow"
        else:
            classification = "upcoming"

    return {
        "id": reminder.id,
        "type": "reminder",
        "title": reminder.title,
        "description": None,
        "reminder_time": reminder_time,
        "status": reminder.status,
        "priority": "medium",
        "urgency": urgency,
        "priority_score": urgency,
        "classification": classification,
    }


def build_intelligence(
    tasks: list,
    payments: list,
    events: list,
    reminders: list,
) -> dict:
    """
    Build the complete LifeOps intelligence layer.
    """

    now = datetime.now(INDIA_TZ).replace(tzinfo=None)
    today = now.date()

    analyzed = []

    # ---------------------------------------------
    # TASKS
    # ---------------------------------------------

    for task in tasks:
        if task.deadline is not None:
            analyzed.append(
                analyze_task(
                    task,
                    today,
                )
            )

    # ---------------------------------------------
    # PAYMENTS
    # ---------------------------------------------

    for payment in payments:
        if payment.due_date is not None:
            analyzed.append(
                analyze_payment(
                    payment,
                    today,
                )
            )

    # ---------------------------------------------
    # EVENTS
    # ---------------------------------------------

    for event in events:
        if event.start_time is not None:
            analyzed.append(
                analyze_event(
                    event,
                    now,
                )
            )

    # ---------------------------------------------
    # REMINDERS
    # ---------------------------------------------

    for reminder in reminders:
        if reminder.reminder_time is not None:
            analyzed.append(
                analyze_reminder(
                    reminder,
                    now,
                )
            )

    # ---------------------------------------------
    # SORT BY PRIORITY
    # ---------------------------------------------

    analyzed.sort(
        key=lambda item: (
            -item["priority_score"],
            item["title"].lower(),
        )
    )

    # ---------------------------------------------
    # CLASSIFY
    # ---------------------------------------------

    overdue = [
        item
        for item in analyzed
        if item["classification"] == "overdue"
    ]

    today_items = [
        item
        for item in analyzed
        if item["classification"] == "today"
    ]

    tomorrow = [
        item
        for item in analyzed
        if item["classification"] == "tomorrow"
    ]

    this_week = [
        item
        for item in analyzed
        if item["classification"] == "this_week"
    ]

    upcoming = [
        item
        for item in analyzed
        if item["classification"] == "upcoming"
    ]

    # ---------------------------------------------
    # TOP PRIORITIES
    # ---------------------------------------------

    top_actions = analyzed[:5]

    # ---------------------------------------------
    # INTELLIGENCE SUMMARY
    # ---------------------------------------------

    if overdue:
        summary = (
            f"You have {len(overdue)} overdue "
            "action"
            + ("s." if len(overdue) != 1 else ".")
        )

    elif today_items:
        summary = (
            f"You have {len(today_items)} important "
            "action"
            + ("s." if len(today_items) != 1 else "")
            + " to handle today."
        )

    elif tomorrow:
        summary = (
            "Nothing urgent is due today. "
            "You have actions coming up tomorrow."
        )

    else:
        summary = (
            "You are on track. "
            "No urgent actions require attention today."
        )

    return {
        "summary": summary,
        "total_actions": len(analyzed),
        "overdue_count": len(overdue),
        "today_count": len(today_items),
        "tomorrow_count": len(tomorrow),
        "this_week_count": len(this_week),
        "upcoming_count": len(upcoming),
        "top_actions": top_actions,
        "overdue": overdue,
        "today": today_items,
        "tomorrow": tomorrow,
        "this_week": this_week,
        "upcoming": upcoming,
    }