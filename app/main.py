from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from app.config import settings
from app.routers import (
    users, 
    events, 
    vendors, 
    recommendations, 
    schedules, 
    event_vendors, 
    ai_orchestrations, 
    ai_suggestions
)

app = FastAPI(
    title="Cloud9 Events API",
    description="Backend API for Cloud9 Events planner connecting to Supabase database",
    version="1.1.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Set up CORS middleware to allow requests from frontend (usually localhost:3000, localhost:5173, etc.)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust in production to restrict to frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Routers under /api prefix
app.include_router(users.router, prefix="/api")
app.include_router(events.router, prefix="/api")
app.include_router(vendors.router, prefix="/api")
app.include_router(recommendations.router, prefix="/api")
app.include_router(schedules.router, prefix="/api")
app.include_router(event_vendors.router, prefix="/api")
app.include_router(ai_orchestrations.router, prefix="/api")
app.include_router(ai_suggestions.router, prefix="/api")

@app.get("/health", tags=["Health"])
def health_check():
    """
    Simple health check route to verify backend is up and running.
    """
    return {"status": "healthy", "service": "Cloud9 Events API"}

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=True
    )
