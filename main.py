"""
KHEIRIAITrades - Trading Intelligence Terminal
FastAPI Backend - Main Application Entry Point
"""

import os
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
import sentry_sdk
from contextlib import asynccontextmanager

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Sentry for error monitoring
SENTRY_DSN = os.getenv("SENTRY_DSN")
if SENTRY_DSN:
    sentry_sdk.init(dsn=SENTRY_DSN, traces_sample_rate=1.0)

# Import routers
from routers import signals, trading, portfolio, alerts, health

# Lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application startup and shutdown."""
    logger.info("🚀 KHEIRIAITrades Backend Starting...")
    yield
    logger.info("🛑 KHEIRIAITrades Backend Shutting Down...")

# Create FastAPI app
app = FastAPI(
    title="KHEIRIAITrades API",
    description="Trading Intelligence Terminal with Three AI Engines",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="/api", tags=["health"])
app.include_router(signals.router, prefix="/api", tags=["signals"])
app.include_router(trading.router, prefix="/api", tags=["trading"])
app.include_router(portfolio.router, prefix="/api", tags=["portfolio"])
app.include_router(alerts.router, prefix="/api", tags=["alerts"])

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    if SENTRY_DSN:
        sentry_sdk.capture_exception(exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "error": str(exc)}
    )

# Root endpoint
@app.get("/")
async def root():
    return {
        "name": "KHEIRIAITrades",
        "status": "operational",
        "version": "1.0.0",
        "engines": ["PathFinder", "PulseEngine", "RegimeIQ"]
    }

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)
