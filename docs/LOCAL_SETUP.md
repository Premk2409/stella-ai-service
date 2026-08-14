# Stella AI - Local Setup & Run Guide

To get the API, database, and local AI engines up and running locally, follow these steps.

## Prerequisites
- **Python 3.12**
- **Docker & Docker Compose**
- **Ollama** (optional, for local LLM execution)

## Step 1: Clone & Configure Env
Copy the example environment file and configure variables:
```bash
cp .env.example .env
```
Ensure `.env` matches your keys.

## Step 2: Spin Up Database Services
Start the PostgreSQL container (includes `pgvector` pre-installed and mapped on port 5432):
```bash
docker-compose up -d
```

## Step 3: Local Environment Setup
Install dependencies and activate the virtual environment:
```bash
uv venv
source .venv/bin/activate
uv pip sync uv.lock
```

## Step 4: Launch FastAPI Application
Start the FastAPI server:
```bash
python -m app.main
```
The application will launch on `http://localhost:8000`. You can visit Swagger docs at `http://localhost:8000/docs`.

## Step 5: Pull Ollama Models (Model Routing)
Stella AI uses model routing to optimize response times. Pull both models before starting:
```bash
# Pull fast conversational chat model (Phi-3 Mini)
ollama pull phi3:mini

# Pull deep analytical reasoning model (Llama 3.1)
ollama pull llama3.1
```
- **Phi-3 Mini**: Handles real-time verbal chat and quick conversational transitions.
- **Llama 3.1**: Handles deep resume parsing, context analysis, and candidate evaluations.
