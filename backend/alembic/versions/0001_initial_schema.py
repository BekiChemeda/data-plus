"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-06-05

Creates all DataPlus tables: users, datasets, dataset_columns, dataset_rows,
dataset_members, dataset_exports, training_runs.
"""
from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    global_role = sa.Enum(
        "admin", "owner", "reviewer", "contributor", "viewer", name="global_role"
    )
    task_type = sa.Enum(
        "translation", "pos_tagging", "sentiment_analysis", "text_classification", "other",
        name="task_type",
    )
    visibility = sa.Enum("public", "private", name="visibility")
    dataset_status = sa.Enum("draft", "active", "archived", name="dataset_status")
    data_type = sa.Enum("text", "number", "boolean", "category", name="data_type")
    review_status = sa.Enum("pending", "approved", "rejected", name="review_status")
    dataset_role = sa.Enum("owner", "reviewer", "contributor", "viewer", name="dataset_role")
    export_format = sa.Enum("csv", "jsonl", name="export_format")
    training_status = sa.Enum(
        "pending", "running", "completed", "failed", name="training_status"
    )

    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("full_name", sa.String(length=120), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("global_role", global_role, nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "datasets",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("task_type", task_type, nullable=False),
        sa.Column("source_language", sa.String(length=100), nullable=True),
        sa.Column("target_language", sa.String(length=100), nullable=True),
        sa.Column("visibility", visibility, nullable=False),
        sa.Column("status", dataset_status, nullable=False),
        sa.Column("owner_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_datasets_name", "datasets", ["name"])
    op.create_index("ix_datasets_owner_id", "datasets", ["owner_id"])

    op.create_table(
        "dataset_columns",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("dataset_id", sa.Integer(), sa.ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("display_name", sa.String(length=150), nullable=False),
        sa.Column("data_type", data_type, nullable=False),
        sa.Column("is_required", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("min_length", sa.Integer(), nullable=True),
        sa.Column("max_length", sa.Integer(), nullable=True),
        sa.Column("regex_rule", sa.String(length=500), nullable=True),
        sa.Column("allowed_values", postgresql.JSONB(), nullable=True),
        sa.Column("order_index", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("dataset_id", "name", name="uq_dataset_column_name"),
    )
    op.create_index("ix_dataset_columns_dataset_id", "dataset_columns", ["dataset_id"])

    op.create_table(
        "dataset_rows",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("dataset_id", sa.Integer(), sa.ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False),
        sa.Column("values_json", postgresql.JSONB(), nullable=False),
        sa.Column("submitted_by", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("review_status", review_status, nullable=False),
        sa.Column("rejection_reason", sa.Text(), nullable=True),
        sa.Column("reviewed_by", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_dataset_rows_dataset_id", "dataset_rows", ["dataset_id"])
    op.create_index("ix_dataset_rows_submitted_by", "dataset_rows", ["submitted_by"])
    op.create_index("ix_dataset_rows_review_status", "dataset_rows", ["review_status"])

    op.create_table(
        "dataset_members",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("dataset_id", sa.Integer(), sa.ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("role", dataset_role, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("dataset_id", "user_id", name="uq_dataset_member"),
    )
    op.create_index("ix_dataset_members_dataset_id", "dataset_members", ["dataset_id"])
    op.create_index("ix_dataset_members_user_id", "dataset_members", ["user_id"])

    op.create_table(
        "dataset_exports",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("dataset_id", sa.Integer(), sa.ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False),
        sa.Column("export_format", export_format, nullable=False),
        sa.Column("file_path", sa.String(length=500), nullable=False),
        sa.Column("row_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_by", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_dataset_exports_dataset_id", "dataset_exports", ["dataset_id"])

    op.create_table(
        "training_runs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("dataset_id", sa.Integer(), sa.ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False),
        sa.Column("model_name", sa.String(length=150), nullable=False),
        sa.Column("input_column", sa.String(length=100), nullable=False),
        sa.Column("label_column", sa.String(length=100), nullable=False),
        sa.Column("metrics_json", postgresql.JSONB(), nullable=True),
        sa.Column("model_path", sa.String(length=500), nullable=True),
        sa.Column("status", training_status, nullable=False),
        sa.Column("created_by", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_training_runs_dataset_id", "training_runs", ["dataset_id"])


def downgrade() -> None:
    op.drop_table("training_runs")
    op.drop_table("dataset_exports")
    op.drop_table("dataset_members")
    op.drop_table("dataset_rows")
    op.drop_table("dataset_columns")
    op.drop_index("ix_datasets_owner_id", table_name="datasets")
    op.drop_index("ix_datasets_name", table_name="datasets")
    op.drop_table("datasets")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")

    for enum_name in (
        "training_status",
        "export_format",
        "dataset_role",
        "review_status",
        "data_type",
        "dataset_status",
        "visibility",
        "task_type",
        "global_role",
    ):
        op.execute(f"DROP TYPE IF EXISTS {enum_name}")
