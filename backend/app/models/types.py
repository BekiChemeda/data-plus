"""Portable column types.

JSONB on PostgreSQL (the production database), falling back to generic JSON on
other backends such as SQLite (used for fast unit tests).
"""
from __future__ import annotations

from sqlalchemy import JSON
from sqlalchemy.dialects.postgresql import JSONB

# Use JSONB on Postgres, plain JSON elsewhere.
JSONType = JSONB().with_variant(JSON(), "sqlite")
