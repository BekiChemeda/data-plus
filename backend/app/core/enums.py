"""Enumerations shared across the application."""
from __future__ import annotations

from enum import Enum


class GlobalRole(str, Enum):
    """A user's platform-wide role."""

    admin = "admin"
    owner = "owner"
    reviewer = "reviewer"
    contributor = "contributor"
    viewer = "viewer"


class DatasetRole(str, Enum):
    """A user's role within a specific dataset (membership)."""

    owner = "owner"
    reviewer = "reviewer"
    contributor = "contributor"
    viewer = "viewer"


class TaskType(str, Enum):
    translation = "translation"
    pos_tagging = "pos_tagging"
    sentiment_analysis = "sentiment_analysis"
    text_classification = "text_classification"
    other = "other"


class Visibility(str, Enum):
    public = "public"
    private = "private"


class DatasetStatus(str, Enum):
    draft = "draft"
    active = "active"
    archived = "archived"


class DataType(str, Enum):
    text = "text"
    number = "number"
    boolean = "boolean"
    category = "category"


class ReviewStatus(str, Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class ExportFormat(str, Enum):
    csv = "csv"
    jsonl = "jsonl"


class TrainingStatus(str, Enum):
    pending = "pending"
    running = "running"
    completed = "completed"
    failed = "failed"
