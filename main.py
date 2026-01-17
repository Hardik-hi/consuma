"""Main FastAPI application entry point."""
from fastapi import FastAPI

from routers import payment_router
from routers.health import router as health_router
from routers.requests import router as requests_router

app = FastAPI(
    title="Payment Processing API",
    version="1.0.0",
    description="API for processing payments synchronously and asynchronously"
)

# Include routers
app.include_router(health_router)
app.include_router(payment_router)
app.include_router(requests_router)