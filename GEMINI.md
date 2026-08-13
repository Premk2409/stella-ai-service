# Project Instructions & Conventions

This file documents the conventions, architectures, and guidelines for the Stella AI Interviewer backend. All future AI sessions should follow these rules strictly.

## 1. Tech Stack & Standards
- **Framework**: FastAPI (Async-first) with Uvicorn.
- **Language**: Python 3.12 with absolute type hints, strict type-checking, and no dynamic hacks.
- **Database**: PostgreSQL with `pgvector` extension.
- **ORM**: SQLAlchemy (Async Engine & Session) with declarative mapping.
- **AI Framework**: LangChain and LangGraph for agent workflows.
- **Pydantic**: Pydantic v2 for data validation, settings management, and request/response serialization.

## 2. Directory Structure Conventions
- `backend/app/main.py`: Application entrypoint, CORS setup, exception handlers.
- `backend/app/config/`: Configuration (settings, database connection).
- `backend/app/models/`: Declarative models (mapped classes representing DB tables).
- `backend/app/schemas/`: Input/Output Pydantic schemas.
- `backend/app/repositories/`: Database query abstraction (CRUD) using async SQLAlchemy sessions.
- `backend/app/services/`: Core business logic, integrating LLMs and DB repositories.
- `backend/app/agents/`: Orchestration of LLMs and workflows using LangGraph and LangChain.
- `backend/app/vector/`: pgvector-specific logic for storage, searching, and chunking.
- `backend/app/llm/`: Configurable adapter clients for Ollama, OpenAI, and Gemini APIs.
- `backend/app/prompts/`: Raw markdown prompts loaded dynamically by agents.
- `docs/`: Markdown architectural blueprints, designs, and API guides.

## 3. Database Integrity & Design
- Tables mapped in SQLAlchemy must include exact types and relationship declarations.
- Explicit mapping: use `mapped_column` with explicit type specifications.
- Maintain relationships correctly using `relationship()` with `back_populates` where applicable.
- Vector columns must use the `Vector` type from `pgvector.sqlalchemy` (e.g. `Vector(1536)`).

## 4. AI & Agent Standards
- **LangGraph Flows**: Define nodes and edges clearly with state schemas.
- **Prompt Management**: Store raw system prompts in `/app/prompts/` as `.md` files to separate prompt text from Python code.
- **Fallback Adapter**: Adapt LLMs to a standard format (Ollama, OpenAI, Gemini) dynamically based on the configuration.

## 5. Development Workflow & Safety
- Use quiet/silent CLI commands to minimize output.
- Run tests on any change to verify functionality.
- Never write credentials/secrets inside files. Load them from `.env` or settings.
