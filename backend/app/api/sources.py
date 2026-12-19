import os
import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.ai.extractor import extract_actions
from app.ai.llm_extractor import extract_actions_with_llm
from app.ai.normalizer import normalize_extraction
from app.ai.validator import validate_item
from app.database.database import get_db
from app.database.models import ProposalDB, SourceDB
from app.models.source import CreateSourceRequest
from app.security import rate_limit_sources
from app.services.document_service import extract_text
MAX_UPLOAD_SIZE = 10 * 1024 * 1024  # 10 MB

router = APIRouter(
    prefix="/sources",
    tags=["Sources"],
)


# ---------------------------------------------------------
# CREATE SOURCE FROM TEXT
# ---------------------------------------------------------

@router.post("/", dependencies=[Depends(rate_limit_sources)])
def create_source(
    request: CreateSourceRequest,
    db: Session = Depends(get_db),
):
    source = SourceDB(
        user_id=1,
        source_type="text",
        title="Captured Information",
        content=request.text,
    )

    db.add(source)
    db.commit()
    db.refresh(source)

    extraction = extract_actions_with_llm(request.text)
    extraction = normalize_extraction(
        extraction,
        request.text,
    )

    proposals = []

    for item in extraction.items:
        errors = validate_item(item)

        payload = item.model_dump(
            mode="json"
        )

        if errors:
            payload["validation_errors"] = errors

        proposal = ProposalDB(
            user_id=1,
            source_id=source.id,
            proposal_type=item.type,
            payload=payload,
            confidence=item.confidence,
            status=(
                "needs_review"
                if errors
                else "pending"
            ),
        )

        db.add(proposal)
        proposals.append(proposal)

    db.commit()

    for proposal in proposals:
        db.refresh(proposal)

    return {
        "source_id": source.id,
        "proposals": [
            {
                "id": proposal.id,
                "type": proposal.proposal_type,
                "confidence": float(
                    proposal.confidence
                ),
                "status": proposal.status,
                "payload": proposal.payload,
            }
            for proposal in proposals
        ],
    }


# ---------------------------------------------------------
# CREATE SOURCE FROM TEXT
# ---------------------------------------------------------

@router.post("/text", dependencies=[Depends(rate_limit_sources)])
def create_text_source(
    request: CreateSourceRequest,
    db: Session = Depends(get_db),
):
    source = SourceDB(
        user_id=1,
        source_type="text",
        title="Captured Information",
        content=request.text,
    )

    db.add(source)
    db.commit()
    db.refresh(source)

    extraction = extract_actions_with_llm(
        request.text
    )

    extraction = normalize_extraction(
        extraction,
        request.text,
    )

    proposals = []

    for item in extraction.items:
        errors = validate_item(item)

        payload = item.model_dump(
            mode="json"
        )

        if errors:
            payload["validation_errors"] = errors

        proposal = ProposalDB(
            user_id=1,
            source_id=source.id,
            proposal_type=item.type,
            payload=payload,
            confidence=item.confidence,
            status=(
                "needs_review"
                if errors
                else "pending"
            ),
        )

        db.add(proposal)
        proposals.append(proposal)

    db.commit()

    for proposal in proposals:
        db.refresh(proposal)

    return {
        "source_id": source.id,
        "proposals": [
            {
                "id": proposal.id,
                "type": proposal.proposal_type,
                "confidence": float(
                    proposal.confidence
                ),
                "status": proposal.status,
                "payload": proposal.payload,
            }
            for proposal in proposals
        ],
    }


# ---------------------------------------------------------
# UPLOAD PDF / IMAGE
# ---------------------------------------------------------

@router.post("/upload", dependencies=[Depends(rate_limit_sources)])
async def upload_source(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    allowed_extensions = {
        ".pdf",
        ".png",
        ".jpg",
        ".jpeg",
        ".webp",
    }

    filename = file.filename or ""
    suffix = Path(filename).suffix.lower()

    # Validate using the actual file extension.
    # This is more reliable because some Flutter
    # file-picker implementations send application/octet-stream.
    if suffix not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=(
                "Unsupported file type. "
                "Upload a PDF or image."
            ),
        )

    # Determine the content type ourselves from
    # the extension instead of trusting the client.
    if suffix == ".pdf":
        detected_content_type = "application/pdf"

    elif suffix == ".png":
        detected_content_type = "image/png"

    elif suffix in {".jpg", ".jpeg"}:
        detected_content_type = "image/jpeg"

    elif suffix == ".webp":
        detected_content_type = "image/webp"

    else:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type.",
        )

    temp_path = None

    try:
        # -------------------------------------------------
        # SAVE UPLOADED FILE TEMPORARILY
        # -------------------------------------------------

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=suffix,
        ) as temp_file:

            temp_path = temp_file.name

            total_size = 0

            while True:
                chunk = await file.read(1024 * 1024)

                if not chunk:
                    break

                total_size += len(chunk)

                if total_size > MAX_UPLOAD_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="File too large. Maximum upload size is 10 MB.",
                    )

                temp_file.write(chunk)

        # -------------------------------------------------
        # EXTRACT TEXT
        # -------------------------------------------------

        try:
            extracted_text = extract_text(
                temp_path,
                detected_content_type,
            )

        except Exception as error:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Failed to extract text from "
                    f"the uploaded file: {error}"
                ),
            )

        if not extracted_text:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Could not extract readable "
                    "text from this file."
                ),
            )

        # -------------------------------------------------
        # CREATE SOURCE
        # -------------------------------------------------

        source = SourceDB(
            user_id=1,
            source_type="document",
            title=filename,
            content=extracted_text,
        )

        db.add(source)
        db.commit()
        db.refresh(source)

        # -------------------------------------------------
        # AI EXTRACTION
        # -------------------------------------------------

        extraction = extract_actions_with_llm(
            extracted_text
        )

        # -------------------------------------------------
        # NORMALIZATION
        # -------------------------------------------------

        extraction = normalize_extraction(
            extraction,
            extracted_text,
        )

        # -------------------------------------------------
        # VALIDATION + PROPOSALS
        # -------------------------------------------------

        proposals = []

        for item in extraction.items:

            errors = validate_item(item)

            payload = item.model_dump(
                mode="json"
            )

            if errors:
                payload["validation_errors"] = errors

            proposal = ProposalDB(
                user_id=1,
                source_id=source.id,
                proposal_type=item.type,
                payload=payload,
                confidence=item.confidence,
                status=(
                    "needs_review"
                    if errors
                    else "pending"
                ),
            )

            db.add(proposal)
            proposals.append(proposal)

        db.commit()

        for proposal in proposals:
            db.refresh(proposal)

        # -------------------------------------------------
        # RESPONSE
        # -------------------------------------------------

        return {
            "source_id": source.id,
            "filename": filename,
            "extracted_text": extracted_text,
            "proposals": [
                {
                    "id": proposal.id,
                    "type": proposal.proposal_type,
                    "confidence": float(
                        proposal.confidence
                    ),
                    "status": proposal.status,
                    "payload": proposal.payload,
                }
                for proposal in proposals
            ],
        }

    finally:
        # -------------------------------------------------
        # DELETE TEMPORARY FILE
        # -------------------------------------------------

        if (
            temp_path
            and os.path.exists(temp_path)
        ):
            os.remove(temp_path)