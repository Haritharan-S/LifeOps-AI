from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.database.models import (
    ActionDB,
    ActionLinkDB,
    EventDB,
    PaymentDB,
    ReminderDB,
)


router = APIRouter(
    prefix="/graph",
    tags=["Action Graph"],
)


# ---------------------------------------------------------
# CREATE RELATIONSHIP
# ---------------------------------------------------------

@router.post("/links")
def create_link(
    request: dict,
    db: Session = Depends(get_db),
):
    source_action_id = request.get(
        "source_action_id"
    )

    target_action_id = request.get(
        "target_action_id"
    )

    relationship = request.get(
        "relationship",
        "related",
    )

    if not source_action_id or not target_action_id:
        raise HTTPException(
            status_code=400,
            detail=(
                "source_action_id and "
                "target_action_id are required."
            ),
        )

    if source_action_id == target_action_id:
        raise HTTPException(
            status_code=400,
            detail="An action cannot link to itself.",
        )

    source_exists = _action_exists(
        db,
        source_action_id,
    )

    target_exists = _action_exists(
        db,
        target_action_id,
    )

    if not source_exists:
        raise HTTPException(
            status_code=404,
            detail="Source action not found.",
        )

    if not target_exists:
        raise HTTPException(
            status_code=404,
            detail="Target action not found.",
        )

    existing = (
        db.query(ActionLinkDB)
        .filter(
            ActionLinkDB.source_action_id
            == source_action_id,
            ActionLinkDB.target_action_id
            == target_action_id,
        )
        .first()
    )

    if existing:
        return existing

    link = ActionLinkDB(
        source_action_id=source_action_id,
        target_action_id=target_action_id,
        relationship=relationship,
    )

    db.add(link)
    db.commit()
    db.refresh(link)

    return link


# ---------------------------------------------------------
# GET ALL LINKS
# ---------------------------------------------------------

@router.get("/links")
def get_links(
    db: Session = Depends(get_db),
):
    return (
        db.query(ActionLinkDB)
        .all()
    )


# ---------------------------------------------------------
# GET RELATED ACTIONS
# ---------------------------------------------------------

@router.get("/actions/{action_id}")
def get_related_actions(
    action_id: int,
    db: Session = Depends(get_db),
):
    if not _action_exists(
        db,
        action_id,
    ):
        raise HTTPException(
            status_code=404,
            detail="Action not found.",
        )

    outgoing = (
        db.query(ActionLinkDB)
        .filter(
            ActionLinkDB.source_action_id
            == action_id
        )
        .all()
    )

    incoming = (
        db.query(ActionLinkDB)
        .filter(
            ActionLinkDB.target_action_id
            == action_id
        )
        .all()
    )

    related_ids = set()

    for link in outgoing:
        related_ids.add(
            link.target_action_id
        )

    for link in incoming:
        related_ids.add(
            link.source_action_id
        )

    actions = []

    for related_id in related_ids:
        action = get_action(
            db,
            related_id,
        )

        if action:
            actions.append(action)

    return {
        "action_id": action_id,
        "related_actions": actions,
        "links": [
            {
                "source_action_id":
                    link.source_action_id,
                "target_action_id":
                    link.target_action_id,
                "relationship":
                    link.relationship,
            }
            for link in (
                outgoing + incoming
            )
        ],
    }


# ---------------------------------------------------------
# DELETE LINK
# ---------------------------------------------------------

@router.delete("/links")
def delete_link(
    source_action_id: int,
    target_action_id: int,
    db: Session = Depends(get_db),
):
    link = (
        db.query(ActionLinkDB)
        .filter(
            ActionLinkDB.source_action_id
            == source_action_id,
            ActionLinkDB.target_action_id
            == target_action_id,
        )
        .first()
    )

    if not link:
        raise HTTPException(
            status_code=404,
            detail="Link not found.",
        )

    db.delete(link)
    db.commit()

    return {
        "message": "Relationship removed."
    }


# ---------------------------------------------------------
# HELPERS
# ---------------------------------------------------------

def _action_exists(
    db: Session,
    action_id: int,
) -> bool:
    return (
        db.query(ActionDB)
        .filter(
            ActionDB.id == action_id,
            ActionDB.user_id == 1,
        )
        .first()
        is not None
        or
        db.query(PaymentDB)
        .filter(
            PaymentDB.id == action_id,
            PaymentDB.user_id == 1,
        )
        .first()
        is not None
        or
        db.query(EventDB)
        .filter(
            EventDB.id == action_id,
            EventDB.user_id == 1,
        )
        .first()
        is not None
        or
        db.query(ReminderDB)
        .filter(
            ReminderDB.id == action_id,
            ReminderDB.user_id == 1,
        )
        .first()
        is not None
    )


def get_action(
    db: Session,
    action_id: int,
):
    task = (
        db.query(ActionDB)
        .filter(
            ActionDB.id == action_id,
            ActionDB.user_id == 1,
        )
        .first()
    )

    if task:
        return {
            "id": task.id,
            "type": "task",
            "title": task.title,
            "description": task.description,
            "deadline": task.deadline,
            "priority": task.priority,
            "status": task.status,
        }

    payment = (
        db.query(PaymentDB)
        .filter(
            PaymentDB.id == action_id,
            PaymentDB.user_id == 1,
        )
        .first()
    )

    if payment:
        return {
            "id": payment.id,
            "type": "payment",
            "title": payment.title,
            "amount": payment.amount,
            "currency": payment.currency,
            "due_date": payment.due_date,
            "status": payment.status,
        }

    event = (
        db.query(EventDB)
        .filter(
            EventDB.id == action_id,
            EventDB.user_id == 1,
        )
        .first()
    )

    if event:
        return {
            "id": event.id,
            "type": "event",
            "title": event.title,
            "description": event.description,
            "start_time": event.start_time,
            "end_time": event.end_time,
            "location": event.location,
        }

    reminder = (
        db.query(ReminderDB)
        .filter(
            ReminderDB.id == action_id,
            ReminderDB.user_id == 1,
        )
        .first()
    )

    if reminder:
        return {
            "id": reminder.id,
            "type": "reminder",
            "title": reminder.title,
            "reminder_time":
                reminder.reminder_time,
            "status": reminder.status,
        }

    return None