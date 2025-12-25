"""
Velvet Rose - FastAPI Backend
Dark Romance Interactive Fiction Platform
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from api import stories, progress, achievements, leaderboard


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("🌹 Velvet Rose API starting...")
    yield
    # Shutdown
    print("🌹 Velvet Rose API shutting down...")


app = FastAPI(
    title="Velvet Rose API",
    description="Backend API for the Velvet Rose dark romance interactive fiction platform",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        # Add CloudFront URL after deployment
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(stories.router, prefix="/api/stories", tags=["Stories"])
app.include_router(progress.router, prefix="/api/progress", tags=["Progress"])
app.include_router(achievements.router, prefix="/api/achievements", tags=["Achievements"])
app.include_router(leaderboard.router, prefix="/api/leaderboard", tags=["Leaderboard"])


@app.get("/")
async def root():
    return {
        "message": "Welcome to Velvet Rose API",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
