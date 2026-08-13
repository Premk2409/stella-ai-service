# Stella AI Interviewer - Backend Service

This is the backend service for the **Stella AI Interviewer**—a production-ready, async FastAPI application orchestrating technical interviews via LangGraph, LangChain, and pgvector.

## Technical Architecture

The service leverages a decoupled, asynchronous design pattern:
- **FastAPI**: Manages async JSON endpoints and low-latency WebSocket communication.
- **SQLAlchemy (Async)**: Offers safe, high-performance database interactions.
- **pgvector**: Extends PostgreSQL to support cosine distance vector embeddings search.
- **LangGraph**: Orchestrates conversation agent states and node behaviors.
- **Pydantic v2**: Handles settings validation and schema schemas.

## Project Structure

```
stella-ai-service/
├── app/
│   ├── api/             # HTTP & WS Routing layer
│   ├── config/          # Configurations & Database setup
│   ├── models/          # Declarative SQLAlchemy models
│   ├── schemas/         # Serialization schemas (Pydantic)
│   ├── repositories/    # Async repository abstraction layer
│   ├── services/        # Business logic services
│   ├── agents/          # LangGraph Workflow definitions & states
│   ├── vector/          # Vector Store (pgvector) integrations
│   ├── llm/             # Adaptable LLM Client wrappers
│   ├── prompts/         # Dynamic prompt markdown guidelines
│   └── main.py          # Application bootstrapper
├── pyproject.toml
└── uv.lock
```

## Setup & Running Guide

Detailed documentation on local execution, database configuration, design blueprints, and Roadmap goals can be found inside the `/docs` folder:
1. Refer to [LOCAL_SETUP.md](docs/LOCAL_SETUP.md) for step-by-step setup instructions.
2. Read [ARCHITECTURE.md](docs/ARCHITECTURE.md) to grasp structural flows.
3. Review [DATABASE_DESIGN.md](docs/DATABASE_DESIGN.md) for schema tables mapping details.
4. See [LANGGRAPH_FLOW.md](docs/LANGGRAPH_FLOW.md) for conversational state machine mappings.
5. Visit [API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md) for complete details on HTTP and WebSockets events.
