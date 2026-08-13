# Stella AI - LangGraph State Orchestration

The interview conversation flow behaves like an event-driven State Machine built using **LangGraph**.

## Diagram
```
START
  |
  v
resume_analyzer -----> interview_planner
                             |
                             v
+-------------------> question_generator
|                            |
|                            v
|                     candidate_response (Websocket Halt)
|                            |
|                            v
|                        evaluator
|                            |
|                            v
|                     difficulty_adjustment
|                            |
+--------- [yes] -------- should_continue?
                             |
                           [no]
                             |
                             v
                            END
```

## Description of States
1. **resume_analyzer**: Extracts key skills, frameworks, and experience details from the candidate resume.
2. **interview_planner**: Maps out specific concepts (e.g. databases, concurrency, architecture) to prioritize testing.
3. **question_generator**: Formulates technical questions targeting specified topics and adjusted difficulty.
4. **candidate_response**: Holds execution, waiting for the real-time WebSocket client packet.
5. **evaluator**: Compiles technical scores, communication effectiveness, and granular critiques.
6. **difficulty_adjustment**: Adjusts rating parameters up/down dynamically based on the performance score.
