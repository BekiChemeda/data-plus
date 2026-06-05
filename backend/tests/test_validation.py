"""Unit tests for the row validation engine (no database required)."""
from __future__ import annotations

from app.core.enums import DataType
from app.models.column import DatasetColumn
from app.rows.validation import validate_row


def _col(name: str, **kwargs) -> DatasetColumn:
    defaults = dict(
        dataset_id=1,
        display_name=name,
        data_type=DataType.text,
        is_required=True,
        min_length=None,
        max_length=None,
        regex_rule=None,
        allowed_values=None,
        order_index=0,
    )
    defaults.update(kwargs)
    return DatasetColumn(name=name, **defaults)


def test_required_field_missing():
    cols = [_col("text", is_required=True)]
    result = validate_row(cols, {})
    assert result.valid is False
    assert result.errors[0].field == "text"
    assert "required" in result.errors[0].message.lower()


def test_min_length_violation():
    cols = [_col("text", min_length=5)]
    result = validate_row(cols, {"text": "abc"})
    assert result.valid is False
    assert "Minimum length is 5" in result.errors[0].message


def test_max_length_violation():
    cols = [_col("text", max_length=3)]
    result = validate_row(cols, {"text": "abcdef"})
    assert result.valid is False
    assert "Maximum length is 3" in result.errors[0].message


def test_regex_rule():
    cols = [_col("code", regex_rule=r"[A-Z]{3}")]
    assert validate_row(cols, {"code": "ABC"}).valid is True
    assert validate_row(cols, {"code": "ab"}).valid is False


def test_allowed_values_category():
    cols = [_col("label", data_type=DataType.category, allowed_values=["pos", "neg"])]
    assert validate_row(cols, {"label": "pos"}).valid is True
    bad = validate_row(cols, {"label": "maybe"})
    assert bad.valid is False
    assert "must be one of" in bad.errors[0].message


def test_number_type():
    cols = [_col("score", data_type=DataType.number)]
    assert validate_row(cols, {"score": 4.5}).valid is True
    assert validate_row(cols, {"score": "12"}).valid is True
    assert validate_row(cols, {"score": "abc"}).valid is False


def test_boolean_type():
    cols = [_col("flag", data_type=DataType.boolean)]
    assert validate_row(cols, {"flag": True}).valid is True
    assert validate_row(cols, {"flag": "yes"}).valid is False


def test_unknown_column_rejected():
    cols = [_col("text", is_required=False)]
    result = validate_row(cols, {"text": "hi", "extra": "x"})
    assert result.valid is False
    assert any(e.field == "extra" for e in result.errors)


def test_unknown_column_allowed_when_flagged():
    cols = [_col("text", is_required=False)]
    result = validate_row(cols, {"text": "hi", "extra": "x"}, allow_unknown=True)
    assert result.valid is True


def test_optional_field_absent_is_valid():
    cols = [_col("text", is_required=True), _col("note", is_required=False)]
    result = validate_row(cols, {"text": "hello"})
    assert result.valid is True


def test_valid_translation_row():
    cols = [
        _col("afaan_oromo_text", min_length=5),
        _col("amharic_translation", min_length=2),
        _col("english_translation", is_required=False),
    ]
    values = {
        "afaan_oromo_text": "Ani mana barumsaa deeme.",
        "amharic_translation": "እኔ ወደ ትምህርት ቤት ሄድኩ።",
        "english_translation": "I went to school.",
    }
    assert validate_row(cols, values).valid is True
