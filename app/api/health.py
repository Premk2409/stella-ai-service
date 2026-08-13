from fastapi import APIRouter

router = APIRouter(tags=["Health"])

@router.get("/health")
async def health_check():
    """
    Simpler endpoint to verify the operational state of the backend and services.
    """
    return {
        "status": "healthy",
        "service": "stella-ai-service",
        "version": "1.0.0"
    }
