# Implementation Plan - Stella AI Interviewer AI (Skeleton & Stubs)

We will build a clean, enterprise-ready Python AI backend for the Stella AI Interviewer system.

## 1. Directory Structure

We will populate the existing directory structure in `backend/app` and `docs/`:

- `backend/app/main.py`: The entry point for FastAPI.
- `backend/app/config/settings.py` & `database.py`: Configuration using Pydantic Settings and Database connection setup using SQLAlchemy.
- `backend/app/models/`: SQLAlchemy models for users, candidates, resumes, interviews, evaluations, and conversation history.
- `backend/app/schemas/`: Pydantic schemas for request/response serialization.
- `backend/app/repositories/`: Repository pattern for database queries.
- `backend/app/services/`: Services for resume parsing, embedding, evaluation, and interview flows.
- `backend/app/agents/`: LangGraph orchestrators and LLM adapters.
- `backend/app/vector/`: pgvector store integration.
- `backend/app/llm/`: Ollama, OpenAI, and Gemini clients.
- `backend/app/prompts/`: Prompts for interviewer, evaluator, and question generator.
- `docs/`: Markdown files describing the architecture, database design, LangGraph flows, etc.
- `GEMINI.md`: Development guidelines for the AI assistant.

## 2. Approach & Libraries

- **FastAPI** + **Uvicorn** for async HTTP and WebSocket.
- **SQLAlchemy** (Async) for database ORM.
- **pgvector** for vector database integration.
- **LangChain** and **LangGraph** for building the agentic conversational workflow.
- **Pydantic v2** for schemas and configuration.

## 3. Detailed Files List

We will create/update the following files:

- `GEMINI.md`
- `backend/app/main.py`
- `backend/app/config/settings.py`
- `backend/app/config/database.py`
- `backend/app/models/user.py`
- `backend/app/models/candidate.py`
- `backend/app/models/resume.py`
- `backend/app/models/interview.py`
- `backend/app/models/evaluation.py`
- `backend/app/schemas/candidate_schema.py`
- `backend/app/schemas/interview_schema.py`
- `backend/app/schemas/evaluation_schema.py`
- `backend/app/repositories/candidate_repository.py`
- `backend/app/repositories/resume_repository.py`
- `backend/app/repositories/interview_repository.py`
- `backend/app/services/resume_parser.py`
- `backend/app/services/embedding_service.py`
- `backend/app/services/interview_service.py`
- `backend/app/services/evaluation_service.py`
- `backend/app/agents/interviewer_agent.py`
- `backend/app/agents/question_generator_agent.py`
- `backend/app/agents/evaluator_agent.py`
- `backend/app/agents/graph.py`
- `backend/app/vector/pgvector_store.py`
- `backend/app/vector/similarity_search.py`
- `backend/app/llm/ollama_client.py`
- `backend/app/llm/openai_client.py`
- `backend/app/llm/gemini_client.py`
- `backend/app/prompts/interviewer_prompt.md`
- `backend/app/prompts/evaluator_prompt.md`
- `backend/app/prompts/question_generation_prompt.md`
- `docs/ARCHITECTURE.md`
- `docs/DATABASE_DESIGN.md`
- `docs/LANGGRAPH_FLOW.md`
- `docs/API_DOCUMENTATION.md`
- `docs/LOCAL_SETUP.md`
- `docs/AI_AGENT_DESIGN.md`
- `docs/ROADMAP.md`
- `README.md`
