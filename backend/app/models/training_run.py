from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import TrainingStatus
from app.database import Base
from app.models.types import JSONType

if TYPE_CHECKING:
    from app.models.dataset import Dataset


class TrainingRun(Base):
    __tablename__ = "training_runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    dataset_id: Mapped[int] = mapped_column(
        ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False, index=True
    )
    model_name: Mapped[str] = mapped_column(String(150), nullable=False)
    input_column: Mapped[str] = mapped_column(String(100), nullable=False)
    label_column: Mapped[str] = mapped_column(String(100), nullable=False)
    metrics_json: Mapped[dict | None] = mapped_column(JSONType, nullable=True)
    model_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    status: Mapped[TrainingStatus] = mapped_column(
        SAEnum(TrainingStatus, name="training_status"),
        default=TrainingStatus.pending,
        nullable=False,
    )
    created_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    dataset: Mapped["Dataset"] = relationship(back_populates="training_runs")
