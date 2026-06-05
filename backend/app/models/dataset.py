from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import DatasetStatus, TaskType, Visibility
from app.database import Base
from app.models.mixins import TimestampMixin

if TYPE_CHECKING:
    from app.models.column import DatasetColumn
    from app.models.export import DatasetExport
    from app.models.member import DatasetMember
    from app.models.row import DatasetRow
    from app.models.training_run import TrainingRun
    from app.models.user import User


class Dataset(Base, TimestampMixin):
    __tablename__ = "datasets"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    task_type: Mapped[TaskType] = mapped_column(
        SAEnum(TaskType, name="task_type"), default=TaskType.other, nullable=False
    )
    source_language: Mapped[str | None] = mapped_column(String(100), nullable=True)
    target_language: Mapped[str | None] = mapped_column(String(100), nullable=True)
    visibility: Mapped[Visibility] = mapped_column(
        SAEnum(Visibility, name="visibility"), default=Visibility.private, nullable=False
    )
    status: Mapped[DatasetStatus] = mapped_column(
        SAEnum(DatasetStatus, name="dataset_status"), default=DatasetStatus.draft, nullable=False
    )
    owner_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    owner: Mapped["User"] = relationship(back_populates="datasets")
    columns: Mapped[list["DatasetColumn"]] = relationship(
        back_populates="dataset",
        cascade="all, delete-orphan",
        order_by="DatasetColumn.order_index",
    )
    rows: Mapped[list["DatasetRow"]] = relationship(
        back_populates="dataset", cascade="all, delete-orphan"
    )
    members: Mapped[list["DatasetMember"]] = relationship(
        back_populates="dataset", cascade="all, delete-orphan"
    )
    exports: Mapped[list["DatasetExport"]] = relationship(
        back_populates="dataset", cascade="all, delete-orphan"
    )
    training_runs: Mapped[list["TrainingRun"]] = relationship(
        back_populates="dataset", cascade="all, delete-orphan"
    )
