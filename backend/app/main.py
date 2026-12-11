from fastapi import Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.database import get_db
from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import Base, engine
from app import models
from app.routers import users, folders, files



@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield
app = FastAPI(
    title="Cloud File Manager API",
    description="Backend API for cloud-based file management and sharing",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(users.router)
app.include_router(folders.router)
app.include_router(files.router)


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