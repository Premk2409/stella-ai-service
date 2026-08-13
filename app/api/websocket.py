import json
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.config.database import AsyncSessionLocal
from app.services.interview_service import InterviewService
from app.services.evaluation_service import EvaluationService
from app.repositories.candidate_repository import CandidateRepository
from app.agents.interviewer_agent import InterviewerAgent
from app.agents.question_generator_agent import QuestionGeneratorAgent
from app.agents.evaluator_agent import EvaluatorAgent

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Websocket"])

@router.websocket("/ws/interview/{session_id}")
async def websocket_interview(websocket: WebSocket, session_id: int):
    """
    WebSocket endpoint handling real-time adaptive AI technical interviews powered by Llama3.1.
    """
    await websocket.accept()
    logger.info(f"WebSocket client connected for session {session_id}")

    # Initialize nodes directly for conversational step executions
    question_gen = QuestionGeneratorAgent()
    evaluator_agent = EvaluatorAgent()
    interviewer_agent = InterviewerAgent()

    # Use a localized context async session to write changes inside WS connection
    async with AsyncSessionLocal() as db:
        interview_service = InterviewService(db)
        eval_service = EvaluationService(db)
        candidate_repo = CandidateRepository(db)

        # Fetch session and candidate to initialize state
        session_obj = await interview_service.get_session(session_id)
        if not session_obj:
            logger.error(f"Interview session {session_id} not found in DB. Closing socket.")
            await websocket.close(code=1008)
            return

        candidate = await candidate_repo.get_by_id(session_obj.candidate_id)
        skills = candidate.skills if candidate and candidate.skills else ["Python", "FastAPI"]
        experience_level = str(candidate.experience) if candidate else "Mid-level"

        # State initialization matching LangGraph AgentState structure
        state = {
            "session_id": session_id,
            "candidate_id": session_obj.candidate_id,
            "experience_level": experience_level,
            "skills": skills,
            "history": [],
            "candidate_answer": "",
            "interviewer_question": "",
            "next_question": "",
            "evaluation_result": {},
            "difficulty": "medium",
            "turn_count": 0
        }

        # 1. Generate the initial customized technical question using Llama3.1
        logger.info(f"Generating initial question for skills: {skills}")
        res = await question_gen.run(state)
        next_question = res["next_question"]
        
        # Format voice speech greeting transition using InterviewerAgent
        state["next_question"] = next_question
        voice_res = await interviewer_agent.run(state)
        stella_verbal_question = voice_res["interviewer_question"]

        # Save question to DB and update state
        await interview_service.add_interviewer_question(session_id, stella_verbal_question)
        state["interviewer_question"] = stella_verbal_question
        state["history"] = voice_res["history"]

        # Send Stella's verbal question greeting to client
        await websocket.send_json({
            "type": "question",
            "content": stella_verbal_question,
            "turn": state["turn_count"] + 1
        })

        try:
            while True:
                # Wait for client's answers
                data = await websocket.receive_text()
                event = json.loads(data)

                if event.get("type") == "answer":
                    candidate_answer = event.get("text", "")
                    logger.info(f"Received candidate answer: '{candidate_answer}' (turn {state['turn_count'] + 1})")
                    
                    # Store candidate answer in DB and update state
                    await interview_service.add_candidate_answer(session_id, candidate_answer)
                    state["candidate_answer"] = candidate_answer
                    state["history"].append(("candidate", candidate_answer))

                    # 2. Run EvaluatorAgent to score answer and get dynamic feedback
                    eval_res = await evaluator_agent.run(state)
                    evaluation = eval_res["evaluation_result"]
                    state["evaluation_result"] = evaluation

                    # Save evaluation in relational DB
                    await eval_service.evaluate_answer(
                        session_id=session_id,
                        question=state["interviewer_question"],
                        candidate_answer=candidate_answer
                    )

                    # Stream precise evaluation metrics back to candidate
                    await websocket.send_json({
                        "type": "evaluation",
                        "score": evaluation["technical_score"],
                        "feedback": evaluation["feedback"]
                    })

                    # Increment turn count
                    state["turn_count"] += 1

                    # 3. Check for completion (standard 5-turn interview)
                    if state["turn_count"] >= 5:
                        logger.info(f"Session {session_id} successfully completed 5 technical turns.")
                        await websocket.send_json({
                            "type": "completed",
                            "message": "All interview turns have been successfully completed!"
                        })
                        break

                    # 4. Adjust difficulty dynamically based on evaluation score
                    score = evaluation.get("technical_score", 80)
                    current_diff = state["difficulty"]
                    if score > 85:
                        state["difficulty"] = "hard"
                    elif score < 65:
                        state["difficulty"] = "easy"
                    else:
                        state["difficulty"] = "medium"
                    logger.info(f"Difficulty adjusted from {current_diff} -> {state['difficulty']}")

                    # 5. Generate next tailored question based on adjusted difficulty & history
                    res = await question_gen.run(state)
                    state["next_question"] = res["next_question"]

                    # Format Stella's spoken transition wrapper
                    voice_res = await interviewer_agent.run(state)
                    stella_verbal_question = voice_res["interviewer_question"]

                    # Save question to DB, update state, and stream to client
                    await interview_service.add_interviewer_question(session_id, stella_verbal_question)
                    state["interviewer_question"] = stella_verbal_question
                    state["history"] = voice_res["history"]

                    await websocket.send_json({
                        "type": "question",
                        "content": stella_verbal_question,
                        "turn": state["turn_count"] + 1
                    })

        except WebSocketDisconnect:
            logger.info(f"WebSocket client disconnected for session {session_id}")
            await interview_service.finish_interview(session_id)
        except Exception as e:
            logger.error(f"WebSocket error in session {session_id}: {e}", exc_info=True)
            try:
                await websocket.close()
            except Exception:
                pass
