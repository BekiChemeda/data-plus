"""Row submission, listing, editing, validation, and bulk upload endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends, File, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.core.enums import ReviewStatus
from app.core.exceptions import BadRequestError, ForbiddenError, NotFoundError
from app.core.permissions import can_contribute_dataset, can_view_dataset
from app.database import get_db
from app.dependencies import get_current_active_user, get_dataset_or_404
from app.models.dataset import Dataset
from app.models.row import DatasetRow
from app.models.user import User
from app.rows import service
from app.rows.schemas import (
    BulkUploadResult,
    RejectRequest,  # noqa: F401  (kept for symmetry; reject lives in review module)
    RowCreate,
    RowRead,
    RowUpdate,
)
from app.rows.validation import validate_row
from app.schemas.common import Message, ValidationResult
from app.utils.pagination import PageParams

router = APIRouter(prefix="/datasets/{dataset_id}/rows", tags=["rows"])

MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB


def _get_row_or_404(db: Session, dataset_id: int, row_id: int) -> DatasetRow:
    row = db.get(DatasetRow, row_id)
    if row is None or row.dataset_id != dataset_id:
        raise NotFoundError("Row not found")
    return row


@router.post("", response_model=RowRead, status_code=status.HTTP_201_CREATED)
def create_row(
    payload: RowCreate,
    dataset: Dataset = Depends(get_dataset_or_404),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if not can_contribute_dataset(db, dataset, current_user):
        raise ForbiddenError("You cannot submit rows to this dataset")

    columns = service.get_columns(db, dataset.id)
    result = validate_row(columns, payload.values)
    if not result.valid:
        raise BadRequestError(
            detail={"message": "Row validation failed", "errors": [e.model_dump() for e in result.errors]}
        )
    return service.create_row(db, dataset, payload.values, current_user)


@router.post("/validate", response_model=ValidationResult)
def validate_row_endpoint(
    payload: RowCreate,
    dataset: Dataset = Depends(get_dataset_or_404),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> ValidationResult:
    if not can_view_dataset(db, dataset, current_user):
        raise ForbiddenError("You cannot access this dataset")
    columns = service.get_columns(db, dataset.id)
    return validate_row(columns, payload.values)


@router.get("", response_model=dict)
def list_rows(
    dataset: Dataset = Depends(get_dataset_or_404),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    review_status: ReviewStatus | None = Query(default=None),
    search: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
):
    if not can_view_dataset(db, dataset, current_user):
        raise ForbiddenError("You cannot view this dataset")
    rows, total, pages = service.list_rows(
        db, dataset.id, PageParams(page=page, page_size=page_size), review_status, search
    )
    return {
        "items": [RowRead.model_validate(r).model_dump(mode="json") for r in rows],
        "page": page,
        "page_size": page_size,
        "total": total,
        "total_pages": pages,
    }


@router.get("/{row_id}", response_model=RowRead)
def get_row(
    row_id: int,
    dataset: Dataset = Depends(get_dataset_or_404),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if not can_view_dataset(db, dataset, current_user):
        raise ForbiddenError("You cannot view this dataset")
    return _get_row_or_404(db, dataset.id, row_id)


@router.patch("/{row_id}", response_model=RowRead)
def update_row(
    row_id: int,
    payload: RowUpdate,
    dataset: Dataset = Depends(get_dataset_or_404),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    row = _get_row_or_404(db, dataset.id, row_id)
    # Submitter can edit their own row; managers can edit any row.
    from app.core.permissions import can_manage_dataset

    if row.submitted_by != current_user.id and not can_manage_dataset(db, dataset, current_user):
        raise ForbiddenError("You cannot edit this row")

    columns = service.get_columns(db, dataset.id)
    result = validate_row(columns, payload.values)
    if not result.valid:
        raise BadRequestError(
            detail={"message": "Row validation failed", "errors": [e.model_dump() for e in result.errors]}
        )
    return service.update_row(db, row, payload.values)


@router.delete("/{row_id}", response_model=Message)
def delete_row(
    row_id: int,
    dataset: Dataset = Depends(get_dataset_or_404),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Message:
    row = _get_row_or_404(db, dataset.id, row_id)
    from app.core.permissions import can_manage_dataset

    if row.submitted_by != current_user.id and not can_manage_dataset(db, dataset, current_user):
        raise ForbiddenError("You cannot delete this row")
    db.delete(row)
    db.commit()
    return Message(detail="Row deleted")


@router.post("/bulk-upload", response_model=BulkUploadResult)
async def bulk_upload(
    dataset: Dataset = Depends(get_dataset_or_404),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    file: UploadFile = File(...),
):
    if not can_contribute_dataset(db, dataset, current_user):
        raise ForbiddenError("You cannot submit rows to this dataset")
    if not (file.filename or "").lower().endswith(".csv"):
        raise BadRequestError("Only .csv files are supported")

    raw = await file.read()
    if len(raw) > MAX_UPLOAD_BYTES:
        raise BadRequestError("File too large (max 10 MB)")
    return service.bulk_upload_csv(db, dataset, raw, current_user)
