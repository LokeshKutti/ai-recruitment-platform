from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from . import config, schemas, security
from .ai import service
from .database import Base, engine
from .routers import candidates, jobs, public


@asynccontextmanager
async def lifespan(app):
    config.check_production_secrets()
    Base.metadata.create_all(engine)  # creates missing tables
    yield


app = FastAPI(title="AI Recruitment Platform", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware, allow_origins=[config.FRONTEND_ORIGIN], allow_methods=["*"], allow_headers=["*"]
)
app.include_router(jobs.router)
app.include_router(candidates.router)
app.include_router(public.router)


@app.post("/api/login")
def login(body: schemas.Login):
    return {"token": security.login(body.username, body.password)}


@app.get("/api/health")
def health():
    return {"status": "ok", "ai_provider": service.provider_name()}


# In production the same server also serves the built React app (frontend/dist).
DIST = (config.BASE_DIR.parent / "frontend" / "dist").resolve()

if DIST.is_dir():
    @app.get("/{path:path}", include_in_schema=False)
    def frontend(path: str):
        if path.startswith("api/"):
            raise HTTPException(404, "Not found")
        file = (DIST / path).resolve()
        if file.is_file() and file.is_relative_to(DIST):
            return FileResponse(file)
        return FileResponse(DIST / "index.html")  # React Router handles the page
