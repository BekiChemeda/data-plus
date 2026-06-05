"""Aggregates all feature routers under the API prefix."""
from __future__ import annotations

from fastapi import APIRouter

from app.auth.router import router as auth_router
from app.columns.router import router as columns_router
from app.datasets.router import router as datasets_router
from app.exports.router import router as exports_router
from app.ml.router import router as ml_router
from app.review.router import router as review_router
from app.rows.router import router as rows_router
from app.stats.router import router as stats_router
from app.users.router import router as users_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(datasets_router)
api_router.include_router(columns_router)
api_router.include_router(rows_router)
api_router.include_router(review_router)
api_router.include_router(exports_router)
api_router.include_router(stats_router)
api_router.include_router(ml_router)
