# Stella AI - Roadmap & Next Steps

This roadmap outlines the features and components slated for integration to make this a production-grade enterprise interview suite.

## Phase 1: Core Skeleton & Architecture (Completed)
- [x] Initial FastAPI async structures & routers.
- [x] Database tables mapped with SQLAlchemy 2.0.
- [x] pgvector store setup and cosine similarity integration.
- [x] Configurable LLM Adapters (OpenAI, Gemini, Ollama).
- [x] LangGraph conversational workflow loop defined.

## Phase 2: Live Integrations (Next)
- [ ] Connect full PDF extraction libraries (e.g. `pypdf`, `pdfplumber`) to standard parser.
- [ ] Fully mount LangGraph state machine inside the WebSocket receive loop.
- [ ] Configure live stream tokens directly inside the WebSocket stream to candidate.
- [ ] Incorporate live code execution environments (sandbox containers) to support dynamic coding exercises.

## Phase 3: Enterprise Features (Future)
- [ ] Single Sign-On (SSO) with OAuth 2.0 (Google/GitHub/Microsoft).
- [ ] Advanced candidate analytics and comprehensive comparative score charts.
- [ ] Automated anti-cheat behavior mapping (voice/tab switching analysis).
- [ ] Custom interview template constructor for HR representatives.
