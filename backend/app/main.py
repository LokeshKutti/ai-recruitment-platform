from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import config, schemas, security
from .ai import service
from .database import Base, engine
from .routers import candidates, jobs, public


@asynccontextmanager
async def lifespan(app):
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
