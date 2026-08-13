# Stella AI - Database Design & Schema Blueprint

The database uses PostgreSQL as its core datastore with the `pgvector` extension enabled for efficient RAG retrieval of resumes, job descriptions, and conversation contextual segments.

## Schema Details

### 1. `users`
- `id` (INT, Primary Key)
- `name` (VARCHAR(255))
- `email` (VARCHAR(255), Unique, Indexed)
- `role` (VARCHAR(50), default='candidate')

### 2. `candidate`
- `id` (INT, Primary Key)
- `user_id` (INT, Foreign Key referencing `users(id)`)
- `experience` (INT)
- `skills` (JSONB / JSON Array)

### 3. `resume`
- `id` (INT, Primary Key)
- `candidate_id` (INT, Foreign Key referencing `candidate(id)`)
- `file_name` (VARCHAR(255))
- `content` (TEXT)
- `embedding` (VECTOR(1536), nullable)

### 4. `job_description`
- `id` (INT, Primary Key)
- `title` (VARCHAR(255))
- `description` (TEXT)
- `embedding` (VECTOR(1536), nullable)

### 5. `interview_session`
- `id` (INT, Primary Key)
- `candidate_id` (INT, Foreign Key referencing `candidate(id)`)
- `status` (VARCHAR(50))
- `started_at` (TIMESTAMP WITH TIMEZONE)
- `ended_at` (TIMESTAMP WITH TIMEZONE)

### 6. `conversation`
- `id` (INT, Primary Key)
- `session_id` (INT, Foreign Key referencing `interview_session(id)`)
- `speaker` (VARCHAR(50))
- `message` (TEXT)
- `embedding` (VECTOR(1536), nullable)
- `created_at` (TIMESTAMP WITH TIMEZONE)

### 7. `evaluation`
- `id` (INT, Primary Key)
- `session_id` (INT, Foreign Key referencing `interview_session(id)`)
- `technical_score` (INT)
- `communication_score` (INT)
- `feedback` (JSONB)
