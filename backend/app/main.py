from fastapi import Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.database import get_db
from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import Base, engine
from app import models
from app.routers import auth, users, folders, files
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
app = FastAPI(
    title="Cloud File Manager API",
    description="Backend API for cloud-based file management and sharing",
    version="1.0.0",
    lifespan=lifespan
)
Instrumentator().instrument(app).expose(app)

app.include_router(users.router)
app.include_router(folders.router)
app.include_router(files.router)
app.include_router(auth.router)


@app.get("/")
def root():
    return {
        "message": "Cloud File Manager API is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }

@app.get("/db-health")
def database_health(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT 1")).scalar_one()

    return {
        "database": "connected",
        "result": result
    }

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8081",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Milestone 12: GHCR image publishing verification.