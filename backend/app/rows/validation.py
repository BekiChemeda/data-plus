"""Row validation engine.

Validates a submitted row's ``values_json`` against a dataset's column
definitions. Pure functions with no database or HTTP dependencies so they are
trivially unit-testable.
"""
from __future__ import annotations

import re
from collections.abc import Iterable
from typing import Any

from app.core.enums import DataType
from app.models.column import DatasetColumn
from app.schemas.common import ValidationErrorItem, ValidationResult


def _coerce_number(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value.strip())
        except ValueError:
            return None
    return None


def _validate_value(column: DatasetColumn, value: Any, errors: list[ValidationErrorItem]) -> None:
    """Validate a single present (non-null) value against its column rules."""
    if column.data_type == DataType.text or column.data_type == DataType.category:
        if not isinstance(value, str):
            errors.append(ValidationErrorItem(field=column.name, message="Value must be text"))
            return
        text = value
        length = len(text)
        if column.min_length is not None and length < column.min_length:
            errors.append(
                ValidationErrorItem(
                    field=column.name,
                    message=f"Minimum length is {column.min_length} characters",
                )
            )
        if column.max_length is not None and length > column.max_length:
            errors.append(
                ValidationErrorItem(
                    field=column.name,
                    message=f"Maximum length is {column.max_length} characters",
                )
            )
        if column.regex_rule:
            try:
                if re.fullmatch(column.regex_rule, text) is None:
                    errors.append(
                        ValidationErrorItem(
                            field=column.name, message="Value does not match the required format"
                        )
                    )
            except re.error:
                # An invalid regex rule should not crash validation.
                errors.append(
                    ValidationErrorItem(
                        field=column.name, message="Column has an invalid regex rule configured"
                    )
                )
        if column.data_type == DataType.category and column.allowed_values:
            if text not in column.allowed_values:
                allowed = ", ".join(column.allowed_values)
                errors.append(
                    ValidationErrorItem(
                        field=column.name, message=f"Value must be one of: {allowed}"
                    )
                )

    elif column.data_type == DataType.number:
        number = _coerce_number(value)
        if number is None:
            errors.append(
                ValidationErrorItem(field=column.name, message="Value must be a number")
            )

    elif column.data_type == DataType.boolean:
        if not isinstance(value, bool):
            errors.append(
                ValidationErrorItem(field=column.name, message="Value must be true or false")
            )


def validate_row(
    columns: Iterable[DatasetColumn],
    values: dict[str, Any],
    *,
    allow_unknown: bool = False,
) -> ValidationResult:
    """Validate ``values`` against ``columns``.

    Checks: required fields, min/max length, regex, allowed category values,
    data type, and (unless ``allow_unknown``) unknown columns.
    """
    errors: list[ValidationErrorItem] = []
    columns = list(columns)
    known_names = {c.name for c in columns}

    if not allow_unknown:
        for key in values:
            if key not in known_names:
                errors.append(
                    ValidationErrorItem(field=key, message="Unknown column is not allowed")
                )

    for column in columns:
        present = column.name in values
        value = values.get(column.name)
        is_empty = value is None or (isinstance(value, str) and value.strip() == "")

        if not present or is_empty:
            if column.is_required:
                errors.append(
                    ValidationErrorItem(field=column.name, message="This field is required")
                )
            continue

        _validate_value(column, value, errors)

    return ValidationResult(valid=len(errors) == 0, errors=errors)
