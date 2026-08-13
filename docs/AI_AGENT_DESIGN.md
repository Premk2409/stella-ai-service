# Stella AI - AI Agent & Prompt Design

The system implements a structured multi-agent loop orchestrating specialized LLM prompt pipelines.

## Agents List

### 1. Interviewer Agent
- **Goal**: Ask deep technical questions while maintaining conversational context.
- **Prompt**: Defined in `app/prompts/interviewer_prompt.md`.
- **Adaptation**: Loads RAG segments from previously answered questions using cosine similarity on candidate messages.

### 2. Evaluator Agent
- **Goal**: Grade answers against standardized expectations and technical facts.
- **Prompt**: Defined in `app/prompts/evaluator_prompt.md`.
- **JSON Structure**: Guarantees raw JSON responses with exact properties (`technical_score`, `communication_score`, `feedback`, `suggested_difficulty_adjustment`).

### 3. Question Generator Agent
- **Goal**: Dynamically formulate original questions matching target technologies.
- **Prompt**: Defined in `app/prompts/question_generation_prompt.md`.
