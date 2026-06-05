"""Seed script: creates an admin user and a sample translation dataset.

Run with:  python -m app.seed
Idempotent: re-running will not duplicate the admin user or sample dataset.
"""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.enums import (
    DataType,
    DatasetStatus,
    GlobalRole,
    ReviewStatus,
    TaskType,
    Visibility,
)
from app.core.security import hash_password
from app.database import SessionLocal
from app.models.column import DatasetColumn
from app.models.dataset import Dataset
from app.models.row import DatasetRow
from app.models.user import User

ADMIN_EMAIL = "admin@dataplus.io"
ADMIN_PASSWORD = "admin12345"
CONTRIBUTOR_EMAIL = "contributor@dataplus.io"
CONTRIBUTOR_PASSWORD = "contrib12345"


def _get_or_create_user(
    db: Session, email: str, full_name: str, password: str, role: GlobalRole
) -> User:
    user = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
    if user:
        return user
    user = User(
        full_name=full_name,
        email=email,
        hashed_password=hash_password(password),
        global_role=role,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def seed() -> None:
    db = SessionLocal()
    try:
        admin = _get_or_create_user(
            db, ADMIN_EMAIL, "DataPlus Admin", ADMIN_PASSWORD, GlobalRole.admin
        )
        contributor = _get_or_create_user(
            db,
            CONTRIBUTOR_EMAIL,
            "Sample Contributor",
            CONTRIBUTOR_PASSWORD,
            GlobalRole.contributor,
        )

        existing = db.execute(
            select(Dataset).where(Dataset.name == "Afaan Oromo to Amharic Translation Dataset")
        ).scalar_one_or_none()
        if existing:
            print("Sample dataset already exists; skipping dataset seed.")
            print(f"Admin login: {ADMIN_EMAIL} / {ADMIN_PASSWORD}")
            return

        dataset = Dataset(
            name="Afaan Oromo to Amharic Translation Dataset",
            description="A sample parallel corpus for Afaan Oromoo to Amharic translation.",
            task_type=TaskType.translation,
            source_language="Afaan Oromoo",
            target_language="Amharic",
            visibility=Visibility.public,
            status=DatasetStatus.active,
            owner_id=admin.id,
        )
        db.add(dataset)
        db.flush()

        columns = [
            DatasetColumn(
                dataset_id=dataset.id,
                name="afaan_oromo_text",
                display_name="Afaan Oromo Text",
                data_type=DataType.text,
                is_required=True,
                min_length=5,
                max_length=500,
                order_index=0,
            ),
            DatasetColumn(
                dataset_id=dataset.id,
                name="amharic_translation",
                display_name="Amharic Translation",
                data_type=DataType.text,
                is_required=True,
                min_length=2,
                max_length=500,
                order_index=1,
            ),
            DatasetColumn(
                dataset_id=dataset.id,
                name="english_translation",
                display_name="English Translation",
                data_type=DataType.text,
                is_required=False,
                max_length=500,
                order_index=2,
            ),
        ]
        db.add_all(columns)

        sample_rows = [
            {
                "afaan_oromo_text": "Ani mana barumsaa deeme.",
                "amharic_translation": "እኔ ወደ ትምህርት ቤት ሄድኩ።",
                "english_translation": "I went to school.",
            },
            {
                "afaan_oromo_text": "Nyaanni kun baay'ee mi'aawaa dha.",
                "amharic_translation": "ይህ ምግብ በጣም ጣፋጭ ነው።",
                "english_translation": "This food is very delicious.",
            },
            {
                "afaan_oromo_text": "Maqaan kee eenyu?",
                "amharic_translation": "ስምህ ማን ነው?",
                "english_translation": "What is your name?",
            },
        ]
        for i, values in enumerate(sample_rows):
            db.add(
                DatasetRow(
                    dataset_id=dataset.id,
                    values_json=values,
                    submitted_by=contributor.id,
                    # Approve the first row so exports have data immediately.
                    review_status=ReviewStatus.approved if i == 0 else ReviewStatus.pending,
                    reviewed_by=admin.id if i == 0 else None,
                )
            )

        db.commit()
        print("Seed complete.")
        print(f"Admin login:       {ADMIN_EMAIL} / {ADMIN_PASSWORD}")
        print(f"Contributor login: {CONTRIBUTOR_EMAIL} / {CONTRIBUTOR_PASSWORD}")
        print(f"Sample dataset id: {dataset.id}")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
