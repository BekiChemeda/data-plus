# DataPlus

**Low-resource multilingual dataset collection and validation platform.**

DataPlus helps teams build machine-learning datasets with custom schemas,
contributor crowd-collection, reviewer approval workflows, validation rules,
statistics, and clean export — purpose-built for low-resource languages and
tasks like translation, POS tagging, sentiment analysis, and text
classification.

---

## Table of contents

- [Problem statement](#problem-statement)
- [Why low-resource dataset infrastructure matters](#why-low-resource-dataset-infrastructure-matters)
- [Features](#features)
- [Tech stack](#tech-stack)
- [Architecture](#architecture)
- [Database schema](#database-schema)
- [API endpoints](#api-endpoints)
- [Setup](#setup)
- [Example workflow](#example-workflow)
- [Machine learning module](#machine-learning-module)
- [Future scalability plan](#future-scalability-plan)
- [Limitations](#limitations)
- [Screenshots](#screenshots)

---

## Problem statement

High-quality, well-validated datasets are the bottleneck for machine learning
in low-resource languages. Data is often collected ad hoc in spreadsheets,
without schema enforcement, validation, review, or provenance. The result is
inconsistent, noisy data that is expensive to clean and hard to trust.

DataPlus provides the missing infrastructure: a structured way to **define a
schema**, **collect rows from many contributors**, **validate every submission**,
**review and approve data**, and **export only the clean, approved rows** in
ML-ready formats.

## Why low-resource dataset infrastructure matters

Most languages spoken in the world have little to no curated training data.
Building NLP for these languages depends on community-driven data collection —
but community collection only produces usable datasets if there is structure,
validation, and quality control. DataPlus makes that process repeatable and
trustworthy so contributors, reviewers, and dataset owners can collaborate
without sacrificing data quality.

## Features

- **Authentication & RBAC** — JWT auth with five roles (Admin, Owner, Reviewer,
  Contributor, Viewer) and per-dataset membership.
- **Flexible dataset schemas** — define custom columns per dataset; rows are
  stored as JSONB, so there is **no separate table per dataset**.
- **Validation engine** — required fields, min/max length, regex, allowed
  category values, data-type checks, and rejection of unknown columns.
- **Contributor workflow** — submit rows to public or assigned datasets with
  client- and server-side validation.
- **Review workflow** — approve or reject rows; rejections require a reason.
- **Bulk CSV upload** — import many rows at once with per-row validation report.
- **Statistics** — totals by status, contributor count, and per-column
  completeness.
- **Clean export** — download **approved-only** rows as CSV or JSONL.
- **Baseline ML training** — train a TF-IDF + Logistic Regression text
  classifier directly on approved rows and record evaluation metrics.

## Tech stack

| Layer     | Technology |
|-----------|------------|
| Backend   | FastAPI, SQLAlchemy 2.0, Pydantic v2, Alembic, PostgreSQL (JSONB) |
| Auth      | JWT (python-jose), passlib + bcrypt |
| ML        | scikit-learn (TF-IDF + Logistic Regression), joblib |
| Frontend  | React 18, TypeScript, Vite, Tailwind CSS, Axios, React Router |
| Tooling   | Docker, Docker Compose, Makefile, GitHub Actions, pytest |

## Architecture

A **modular monolith**. The backend is organized by feature module, each with
its own router / service / schema, following a thin-routes, business-logic-in-
services pattern.

```
┌──────────────┐     HTTP/JSON      ┌─────────────────────────────┐
│   Frontend   │ ─────────────────▶ │           FastAPI           │
│ React + Vite │                    │  routers → services → ORM   │
│  (nginx)     │ ◀───────────────── │  JWT auth · RBAC · validate │
└──────────────┘                    └──────────────┬──────────────┘
                                                    │ SQLAlchemy 2.0
                                                    ▼
                                          ┌───────────────────┐
                                          │   PostgreSQL      │
                                          │ metadata + JSONB  │
                                          │ rows + schemas    │
                                          └───────────────────┘
```

```
backend/app/
├── main.py            # app factory, CORS, router mount
├── api.py             # aggregates feature routers under /api
├── config.py          # env-based settings
├── database.py        # engine, session, Base, get_db
├── dependencies.py    # auth, current user, role checks
├── core/              # enums, security (JWT/hash), exceptions, permissions
├── models/            # SQLAlchemy ORM models
├── schemas/           # shared Pydantic schemas
├── auth/ users/       # authentication & user management
├── datasets/          # datasets + membership
├── columns/           # dynamic column definitions
├── rows/              # row CRUD, validation engine, bulk upload
├── review/            # approve / reject
├── exports/           # CSV / JSONL export
├── stats/             # statistics
├── ml/                # preprocessing, train, evaluate, predict
└── utils/             # pagination helpers
```

## Database schema

Seven tables. Dataset rows use **JSONB** for flexible per-dataset schemas while
PostgreSQL handles metadata, relationships, and integrity.

| Table | Purpose | Key columns |
|-------|---------|-------------|
| `users` | accounts & global role | `email` (unique), `hashed_password`, `global_role`, `is_active` |
| `datasets` | dataset metadata | `name`, `task_type`, `source_language`, `target_language`, `visibility`, `status`, `owner_id` |
| `dataset_columns` | dynamic schema | `name`, `data_type`, `is_required`, `min_length`, `max_length`, `regex_rule`, `allowed_values` (JSONB), `order_index` |
| `dataset_rows` | flexible row data | `values_json` (JSONB), `submitted_by`, `review_status`, `rejection_reason`, `reviewed_by`, `reviewed_at` |
| `dataset_members` | per-dataset roles | `dataset_id`, `user_id`, `role` (unique pair) |
| `dataset_exports` | export history | `export_format`, `file_path`, `row_count`, `created_by` |
| `training_runs` | ML run history | `model_name`, `input_column`, `label_column`, `metrics_json` (JSONB), `model_path`, `status` |

### Roles & permissions

- **Admin** — manage all datasets and users.
- **Dataset Owner** — create datasets, define columns, add members/reviewers,
  approve/reject rows, export, train.
- **Reviewer** — approve/reject rows for assigned datasets.
- **Contributor** — submit rows to public or assigned datasets.
- **Viewer** — view public datasets and metadata.

## API endpoints

All routes are prefixed with `/api`. Interactive docs at `/docs`.

**Auth**
```
POST   /api/auth/register
POST   /api/auth/login          # OAuth2 form: username=email, password
GET    /api/auth/me
```

**Datasets**
```
POST   /api/datasets
GET    /api/datasets
GET    /api/datasets/{id}
PATCH  /api/datasets/{id}
DELETE /api/datasets/{id}
GET    /api/datasets/{id}/members      POST .../members      DELETE .../members/{member_id}
```

**Columns**
```
GET    /api/datasets/{id}/columns
POST   /api/datasets/{id}/columns
PATCH  /api/datasets/{id}/columns/{column_id}
DELETE /api/datasets/{id}/columns/{column_id}
```

**Rows**
```
POST   /api/datasets/{id}/rows
POST   /api/datasets/{id}/rows/validate     # dry-run validation
GET    /api/datasets/{id}/rows              # ?review_status=&search=&page=&page_size=
GET    /api/datasets/{id}/rows/{row_id}
PATCH  /api/datasets/{id}/rows/{row_id}
DELETE /api/datasets/{id}/rows/{row_id}
POST   /api/datasets/{id}/rows/bulk-upload  # multipart CSV
```

**Review**
```
POST   /api/datasets/{id}/rows/{row_id}/approve
POST   /api/datasets/{id}/rows/{row_id}/reject     # { "reason": "..." }
```

**Export & stats**
```
GET    /api/datasets/{id}/export/csv
GET    /api/datasets/{id}/export/jsonl
GET    /api/datasets/{id}/stats
```

**ML**
```
GET    /api/datasets/{id}/training
POST   /api/datasets/{id}/training    # { input_column, label_column, model_name? }
```

## Setup

### Option A — Docker (recommended)

```bash
cp .env.example .env          # adjust SECRET_KEY etc.
make up                       # builds & starts db + backend + frontend
make seed                     # create admin user + sample dataset
```

- Frontend: <http://localhost:8080>
- API docs: <http://localhost:8000/docs>

Migrations run automatically on backend start (`alembic upgrade head`).

**Seeded logins:**
- Admin — `admin@dataplus.io` / `admin12345`
- Contributor — `contributor@dataplus.io` / `contrib12345`

Other commands: `make logs`, `make migrate`, `make test`, `make down`.

### Option B — Local development

Backend (needs a running PostgreSQL; set `DATABASE_URL` in `backend/.env`):

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
python -m app.seed
uvicorn app.main:app --reload      # http://localhost:8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev                        # http://localhost:5173 (proxies /api to :8000)
```

### Running tests

```bash
cd backend && pytest               # uses an in-memory SQLite database
```

## Example workflow

1. **Register / log in** as a dataset owner.
2. **Create a dataset** — e.g. *Afaan Oromo to Amharic Translation Dataset*,
   task type `translation`.
3. **Define columns** — `afaan_oromo_text` (text, min 5), `amharic_translation`
   (text, required), `english_translation` (text, optional).
4. **Collect rows** — contributors submit rows (validated on submit) or bulk
   upload a CSV whose headers match the column names.
5. **Review** — a reviewer approves good rows and rejects others with a reason.
6. **Inspect stats** — see approval counts and per-column completeness.
7. **Export** — download approved rows as CSV or JSONL for training.
8. **Train (optional)** — run the baseline classifier on approved rows and view
   accuracy / F1 metrics.

Example validation response for a bad row:

```json
{
  "valid": false,
  "errors": [
    { "field": "afaan_oromo_text", "message": "Minimum length is 5 characters" }
  ]
}
```

## Machine learning module

`backend/app/ml/` is structured as a real pipeline:

- `preprocessing.py` — load `(text, label)` pairs from **approved** rows.
- `train.py` — TF-IDF + Logistic Regression baseline; saves a `joblib` artifact
  and records a `TrainingRun` with metrics.
- `evaluate.py` — accuracy, macro precision/recall/F1.
- `predict.py` — load an artifact and predict labels for new text.

Train via `POST /api/datasets/{id}/training` with an `input_column` and
`label_column`. Requires at least 10 approved rows and 2+ distinct labels. The
exported CSV/JSONL can also be fed into any external training pipeline.

## Future scalability plan

For the MVP, dataset rows are stored in PostgreSQL **JSONB** for simplicity and
flexibility. For very large datasets with millions of rows, DataPlus can evolve
to store large dataset versions as **Parquet or JSONL files in object storage**
such as MinIO or S3, while PostgreSQL remains responsible for metadata, schema
definitions, permissions, reviews, exports, and training-run history.
**Background jobs using Celery and Redis** can be added for bulk validation,
export generation, model training, and large-file processing. The modular
monolith keeps clear service boundaries, so individual concerns can be split
out if independent scaling is ever required.

## Limitations

- This is an **MVP**, not a hardened production system. Use strong secrets, TLS,
  backups, and a reverse proxy before any real deployment.
- Row search scans JSONB cast to text — fine at MVP scale; large datasets would
  benefit from GIN indexes or a search service.
- Model training runs **synchronously** in the request; large training jobs
  should move to a background worker (see scalability plan).
- Exports are generated inline; very large exports should stream from object
  storage.
- No email verification, password reset, or rate limiting yet.

## Screenshots

> Placeholders — add real screenshots here.

| Landing | Dashboard | Dataset detail |
|---------|-----------|----------------|
| `docs/screenshots/landing.png` | `docs/screenshots/dashboard.png` | `docs/screenshots/dataset.png` |

| Columns | Review | Stats |
|---------|--------|-------|
| `docs/screenshots/columns.png` | `docs/screenshots/review.png` | `docs/screenshots/stats.png` |
