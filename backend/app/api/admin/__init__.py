"""
Admin API package.

Split from the monolithic admin.py (421 lines) into focused modules:
- auth.py     - Admin login and profile (~20 lines)
- stats.py    - Dashboard statistics (~80 lines)
- users.py    - User management (~70 lines)
- cases.py    - Case management (~115 lines)
- lawyers.py  - Lawyer management (~105 lines)
- prompt_metrics.py - Prompt metrics & A/B experiments
"""

from fastapi import APIRouter

from app.api.admin.auth import router as auth_router
from app.api.admin.cases import router as cases_router
from app.api.admin.lawyers import router as lawyers_router
from app.api.admin.prompt_metrics import router as prompt_metrics_router
from app.api.admin.stats import router as stats_router
from app.api.admin.users import router as users_router

router = APIRouter(prefix="/admin", tags=["admin"])

router.include_router(auth_router)
router.include_router(stats_router)
router.include_router(users_router)
router.include_router(cases_router)
router.include_router(lawyers_router)
router.include_router(prompt_metrics_router)
