"""Export endpoints: approved rows as CSV / JSONL (streamed downloads)."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.enums import ExportFormat
from app.core.exceptions import ForbiddenError
from app.core.permissions import can_manage_dataset
from app.database import get_db
from app.dependencies import get_current_active_user, get_dataset_or_404
from app.exports import service
from app.models.dataset import Dataset
from app.models.export import DatasetExport
from app.models.user import User

router = APIRouter(prefix="/datasets/{dataset_id}/export", tags=["exports"])


def _slug(name: str) -> str:
    return "".join(c if c.isalnum() else "_" for c in name).strip("_").lower() or "dataset"


def _record_export(
    db: Session, dataset: Dataset, fmt: ExportFormat, row_count: int, user: User
) -> None:
    record = DatasetExport(
        dataset_id=dataset.id,
        export_format=fmt,
        file_path=f"inline://{_slug(dataset.name)}.{fmt.value}",
        row_count=row_count,
        created_by=user.id,
    )
    db.add(record)
    db.commit()


@router.get("/csv")
def export_csv(
    dataset: Dataset = Depends(get_dataset_or_404),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Response:
    if not can_manage_dataset(db, dataset, current_user):
        raise ForbiddenError("You cannot export this dataset")
    content, count = service.export_csv(db, dataset)
    _record_export(db, dataset, ExportFormat.csv, count, current_user)
    filename = f"{_slug(dataset.name)}_approved.csv"
    return Response(
        content=content,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/jsonl")
def export_jsonl(
    dataset: Dataset = Depends(get_dataset_or_404),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Response:
    if not can_manage_dataset(db, dataset, current_user):
        raise ForbiddenError("You cannot export this dataset")
    content, count = service.export_jsonl(db, dataset)
    _record_export(db, dataset, ExportFormat.jsonl, count, current_user)
    filename = f"{_slug(dataset.name)}_approved.jsonl"
    return Response(
        content=content,
        media_type="application/x-ndjson",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
