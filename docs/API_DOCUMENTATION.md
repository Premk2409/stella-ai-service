# Stella AI - API Documentation

The backend exposes fully asynchronous OpenAPI-compliant endpoints.

## 1. REST Endpoints

### 1.1 Health Check
- **URL**: `GET /health`
- **Response (200)**:
```json
{
  "status": "healthy",
  "service": "stella-ai-service",
  "version": "1.0.0"
}
```

### 1.2 Upload Resume
- **URL**: `POST /resume/upload`
- **Parameters**: `candidate_id` (Query, Integer), `file` (Multipart/form-data, PDF/TXT)
- **Response (201)**:
```json
{
  "id": "1",
  "candidate_id": "1",
  "file_name": "resume.pdf",
  "extracted_skills": ["Python", "FastAPI"],
  "confidence_score": 0.95
}
```

### 1.3 Create Session
- **URL**: `POST /interview/session`
- **Parameters**: `candidate_id` (Query, Integer)
- **Response (201)**:
```json
{
  "id": "101",
  "candidate_id": "1",
  "status": "active",
  "started_at": "2026-08-13T12:00:00Z",
  "ended_at": null
}
```

## 2. Real-Time WebSockets

### WebSocket Connection
- **URL**: `/ws/interview/{session_id}`

#### Outgoing Event (Client -> Server)
```json
{
  "type": "answer",
  "text": "candidate technical answer details..."
}
```

#### Incoming Events (Server -> Client)
- **Question Event**:
```json
{
  "type": "question",
  "content": "Explain the difference between SQL and NoSQL?"
}
```
- **Evaluation Event**:
```json
{
  "type": "evaluation",
  "score": 90,
  "feedback": "Perfect response explaining transaction guarantees."
}
```
