import logging
import os
from contextlib import asynccontextmanager

import uvicorn
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import (
    admin,
    auth,
    case_comments,
    case_progress,
    cases,
    feedback,
    lawyer,
    lawyer_cases,
    lawyer_classic_cases,
    leads,
    legal_cases,
    messages,
    meta,
    points,
    public,
    settings,
)
from app.core.exceptions import AppException
from app.database import get_db
from app.services.prompt_metrics_service import prompt_metrics_service

# 配置日志
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: start/stop background services."""
    # Startup
    logger.info("Starting MetricsFlusher background task...")
    await prompt_metrics_service.flusher.start()
    yield
    # Shutdown
    logger.info("Stopping MetricsFlusher (final flush)...")
    await prompt_metrics_service.flusher.stop()


app = FastAPI(
    title="AI Legal API",
    description="AI Legal 法律咨询平台后端 API",
    version="1.0.0",
    lifespan=lifespan,
)

from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

# CORS 配置 - 从环境变量读取允许的域名
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000").split(",")
# 生产环境不应使用 "*"
if os.getenv("ENVIRONMENT") == "production" and "*" in cors_origins:
    logger.warning("CORS 配置为允许所有来源，生产环境不推荐！")

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# GZip 压缩中间件
app.add_middleware(GZipMiddleware, minimum_size=1000)


# 全局异常处理
@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message, "status_code": exc.status_code})


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail, "status_code": exc.status_code})


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(status_code=500, content={"detail": "服务器内部错误，请稍后重试", "status_code": 500})


# Register Routers
app.include_router(auth.router, prefix="/api")
app.include_router(cases.router, prefix="/api")
app.include_router(lawyer.router, prefix="/api")
app.include_router(public.router, prefix="/api")
app.include_router(points.router, prefix="/api")
app.include_router(lawyer_cases.router, prefix="/api")
app.include_router(admin.router, prefix="/api")
app.include_router(settings.router, prefix="/api")
app.include_router(meta.router, prefix="/api")
app.include_router(leads.router, prefix="/api")
app.include_router(case_comments.router, prefix="/api")
app.include_router(lawyer_classic_cases.router, prefix="/api")
app.include_router(lawyer_classic_cases.public_router, prefix="/api")
app.include_router(legal_cases.router, prefix="/api")
app.include_router(feedback.router, prefix="/api")
app.include_router(messages.router, prefix="/api")
app.include_router(case_progress.router, prefix="/api")

# Static file serving for uploads
import os

from fastapi.staticfiles import StaticFiles

upload_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads")
os.makedirs(upload_dir, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=upload_dir), name="uploads")


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/health")
async def health_check(db: AsyncSession = Depends(get_db)):
    try:
        # Try to execute a simple query to check database connection
        await db.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "database": str(e)}


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
