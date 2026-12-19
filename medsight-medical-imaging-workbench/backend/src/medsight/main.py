from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from medsight.api.routes import health, volumes
from medsight.dependencies import get_settings

settings = get_settings()
app = FastAPI(
    title="MedSight Research API",
    version="0.1.0",
    description="Local-first 3D medical imaging research workbench. Not for clinical use.",
    docs_url="/docs",
    redoc_url="/redoc",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.allowed_origins),
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type"],
)
app.include_router(health.router, prefix="/api/v1")
app.include_router(volumes.router, prefix="/api/v1")
