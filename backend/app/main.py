from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import releases, upload, compare, history, admin, health, auth, statistics, confluence, validation, virustotal, notebook, engines
from app.core.config import settings

app = FastAPI(title=settings.APP_NAME, version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8500", "http://localhost:8501", "http://localhost:8502"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, tags=["health"])
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(upload.router, prefix="/api/upload", tags=["upload"])
app.include_router(releases.router, prefix="/api/releases", tags=["releases"])
app.include_router(compare.router, prefix="/api/compare", tags=["compare"])
app.include_router(history.router, prefix="/api/history", tags=["history"])
app.include_router(statistics.router, prefix="/api/statistics", tags=["statistics"])
app.include_router(confluence.router, prefix="/api/confluence", tags=["confluence"])
app.include_router(validation.router, prefix="/api/validation", tags=["validation"])
app.include_router(virustotal.router, prefix="/api/virustotal", tags=["virustotal"])
app.include_router(admin.router, prefix="/api/admin", tags=["admin"])
app.include_router(engines.router, prefix="/api/engines", tags=["engines"])
app.include_router(notebook.router, prefix="/api/notebook", tags=["notebook"])
