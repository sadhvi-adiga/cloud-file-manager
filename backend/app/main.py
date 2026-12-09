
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
