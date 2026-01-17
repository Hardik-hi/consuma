"""Health check and root endpoint routes."""
from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Payment Processing API",
        "version": "1.0.0",
        "endpoints": {
            "/sync": "POST - Synchronous payment processing",
            "/async": "POST - Asynchronous payment processing with webhook"
        }
    }


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
