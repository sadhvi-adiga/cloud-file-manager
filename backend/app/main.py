from fastapi import Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.database import get_db
from fastapi import FastAPI

app = FastAPI(
    title="Cloud File Manager API",
    description="Backend API for cloud-based file management and sharing",
    version="1.0.0"
)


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