# Stella AI Interviewer - Architecture Blueprint

The system follows a modern, decoupled, asynchronous architecture optimized for real-time AI workflows and vector similarity queries.

```
       +-----------------------+
       |   Client (UI / WS)    |
       +-----------+-----------+
                   | (HTTP & WebSockets)
                   v
       +-----------+-----------+
       |     FastAPI Backend   |
       +-----------+-----------+
                   |
     +-------------+-------------+
     |                           |
     v                           v
+----+----+                +-----+-----+
|  Postgres             |  AI Agents  |
|  (pgvector)              | (LangGraph) |
+---------+                +-----+-----+
                                 | (Adapters)
                                 v
                     +-----------+-----------+
                     | OpenAI / Gemini /     |
                     | Local Ollama LLM      |
                     +-----------------------+
```

## Key Modules
1. **API Layer**: Exposes endpoints for Health, Resume uploads, Interview management, and WebSockets.
2. **AI Layer (LangGraph)**: Orchestrates the technical interviewer workflows as a State Machine.
3. **Storage Layer**: Relational database (PostgreSQL) storing sessions and data with `pgvector` for resume embeddings.
4. **LLM Adapters**: Modular, unified clients targeting OpenAI, Google Gemini, and Ollama.
