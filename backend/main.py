
from fastapi import FastAPI

app = FastAPI(
    title="LectureLens API",
    description="Backend for an AI-powered real-time lecture companion",
    version="1.0.0"
)

@app.get("/")
async def root():
    return {
        "message": "LectureLens API is running!"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy"
    }
