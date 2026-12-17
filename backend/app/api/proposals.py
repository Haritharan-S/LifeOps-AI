from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.database.models import ProposalDB
from app.models.action import ApproveAction
from app.services.action_service import approve_action

from app.ai.schemas import ExtractedItem
from app.ai.validator import validate_item
from app.models.proposal import UpdateProposalRequest

router = APIRouter(
    prefix="/proposals",
    tags=["Proposals"]
)


@router.post("/{proposal_id}/approve")
def approve_proposal(
    proposal_id: int,
    db: Session = Depends(get_db),
):
    proposal = db.query(ProposalDB).filter(
        ProposalDB.id == proposal_id,
        ProposalDB.user_id == 1,
    ).first()

    if proposal is None:
        raise HTTPException(
            status_code=404,
            detail="Proposal not found"
        )

    if proposal.status != "pending":
        raise HTTPException(
            status_code=400,
            detail=f"Proposal is already {proposal.status}"
        )

    action = ApproveAction(
        source_id=proposal.source_id,
        **proposal.payload
    )

    record = approve_action(action, db)

    proposal.status = "approved"
    db.commit()

    return {
        "message": "Proposal approved",
        "proposal_id": proposal.id,
        "type": proposal.proposal_type,
        "record_id": record.id,
    }

@router.post("/{proposal_id}/reject")
def reject_proposal(
    proposal_id: int,
    db: Session = Depends(get_db),
):
    proposal = db.query(ProposalDB).filter(
        ProposalDB.id == proposal_id,
        ProposalDB.user_id == 1,
    ).first()

    if proposal is None:
        raise HTTPException(
            status_code=404,
            detail="Proposal not found"
        )

    if proposal.status != "pending":
        raise HTTPException(
            status_code=400,
            detail=f"Proposal is already {proposal.status}"
        )

    proposal.status = "rejected"

    db.commit()
    db.refresh(proposal)

    return {
        "message": "Proposal rejected",
        "proposal_id": proposal.id,
        "status": proposal.status,
    }

@router.put("/{proposal_id}")
def update_proposal(
    proposal_id: int,
    request: UpdateProposalRequest,
    db: Session = Depends(get_db),
):
    proposal = db.query(ProposalDB).filter(
        ProposalDB.id == proposal_id,
        ProposalDB.user_id == 1,
    ).first()

    if proposal is None:
        raise HTTPException(
            status_code=404,
            detail="Proposal not found",
        )

    if proposal.status not in [
        "pending",
        "needs_review",
    ]:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot edit proposal in {proposal.status} status",
        )

    payload = dict(proposal.payload)

    updates = request.model_dump(
        exclude_unset=True,
        mode="json",
    )

    payload.update(updates)

    payload.pop("validation_errors", None)

    item = ExtractedItem.model_validate(payload)

    errors = validate_item(item)

    if errors:
        payload["validation_errors"] = errors
        proposal.status = "needs_review"
    else:
        proposal.status = "pending"

    proposal.payload = payload

    db.commit()
    db.refresh(proposal)

    return {
        "id": proposal.id,
        "type": proposal.proposal_type,
        "status": proposal.status,
        "confidence": float(proposal.confidence),
        "payload": proposal.payload,
    }
@router.get("/pending")
def get_pending_proposals(
    db: Session = Depends(get_db),
):
    proposals = db.query(ProposalDB).filter(
    ProposalDB.user_id == 1,
    ProposalDB.status.in_([
        "pending",
        "needs_review",
    ]),
).order_by(
    ProposalDB.created_at.desc()
).all()
    return [
        {
            "id": proposal.id,
            "source_id": proposal.source_id,
            "type": proposal.proposal_type,
            "confidence": float(proposal.confidence),
            "status": proposal.status,
            "payload": proposal.payload,
            "created_at": proposal.created_at,
        }
        for proposal in proposals
    ]
@router.get("/")
def get_proposals(
    db: Session = Depends(get_db),
):
    proposals = db.query(ProposalDB).filter(
        ProposalDB.user_id == 1,
    ).order_by(
        ProposalDB.created_at.desc()
    ).all()

    return [
        {
            "id": proposal.id,
            "source_id": proposal.source_id,
            "type": proposal.proposal_type,
            "confidence": float(proposal.confidence),
            "status": proposal.status,
            "payload": proposal.payload,
            "created_at": proposal.created_at,
        }
        for proposal in proposals
    ]