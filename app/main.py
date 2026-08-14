import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import health, resume, interview, websocket
from app.config.settings import settings
from app.config.database import engine, Base
from app.models.all_models import *

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("stella-ai-service")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Auto-initialize database tables and pgvector extension
    logger.info("Initializing database tables on startup lifespan...")
    try:
        async with engine.begin() as conn:
            from sqlalchemy import text
            await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
            await conn.run_sync(Base.metadata.create_all)
            
            # Professionally ensure new candidate columns exist in case table was already created
            await conn.execute(text("ALTER TABLE candidate ADD COLUMN IF NOT EXISTS domain VARCHAR(255);"))
            await conn.execute(text("ALTER TABLE candidate ADD COLUMN IF NOT EXISTS seniority_level VARCHAR(50);"))
            await conn.execute(text("ALTER TABLE candidate ADD COLUMN IF NOT EXISTS projects JSON;"))
            
            # Seed a default candidate user to satisfy Candidate foreign key constraint
            await conn.execute(text(
                "INSERT INTO users (id, name, email, role) "
                "VALUES (1, 'Stella Candidate', 'candidate@stella.ai', 'candidate') "
                "ON CONFLICT (id) DO NOTHING;"
            ))
            
            logger.info("Database tables initialized successfully, new columns ensured, and default user seeded!")
    except Exception as e:
        logger.error(f"Error during database table initialization: {e}", exc_info=True)
    yield

app = FastAPI(
    title="Stella AI Interviewer API",
    description="An AI-powered technical interviewer using LangGraph, LangChain, RAG, and pgvector.",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Exception Handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception caught: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred. Please try again later."}
    )

# Register routers
app.include_router(health.router)
app.include_router(resume.router)
app.include_router(interview.router)
app.include_router(websocket.router)

if __name__ == "__main__":
    import uvicorn
    logger.info(f"Starting server at http://{settings.server_host}:{settings.server_port}")
    uvicorn.run(
        "app.main:app",
        host=settings.server_host,
        port=settings.server_port,
        reload=True
    )
