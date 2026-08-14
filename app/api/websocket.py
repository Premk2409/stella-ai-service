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
async def websocket_interview(websocket: WebSocket, session_id: str):
    """
    WebSocket endpoint handling real-time adaptive AI technical interviews powered by Llama3.1.
    Robustly handles both real relational DB sessions and simulated string-based fallback sessions.
    """
    await websocket.accept()
    logger.info(f"WebSocket client connected for session ID: {session_id}")

    # Initialize Ollama-powered agents
    question_gen = QuestionGeneratorAgent()
    evaluator_agent = EvaluatorAgent()
    interviewer_agent = InterviewerAgent()

    # Determine if this is a database-backed session or an in-memory simulation
    try:
        session_int_id = int(session_id)
        is_simulated = False
    except ValueError:
        logger.warning(f"Session ID '{session_id}' is non-integer. Activating graceful simulated in-memory fallback.")
        session_int_id = 1
        is_simulated = True

    async with AsyncSessionLocal() as db:
        interview_service = InterviewService(db)
        eval_service = EvaluationService(db)
        candidate_repo = CandidateRepository(db)

        # Default fallback metadata
        skills = ["Python", "FastAPI", "React", "JavaScript", "Tailwind CSS"]
        experience_level = "Senior (5y+)"
        candidate_id = 1
        domain = "Web Development"
        seniority_level = "Senior"
        projects = []

        if not is_simulated:
            try:
                session_obj = await interview_service.get_session(session_int_id)
                if session_obj:
                    candidate_id = session_obj.candidate_id
                    candidate = await candidate_repo.get_by_id(candidate_id)
                    if candidate:
                        skills = candidate.skills if candidate.skills else skills
                        experience_level = str(candidate.experience) if candidate.experience else experience_level
                        domain = candidate.domain if candidate.domain else domain
                        seniority_level = candidate.seniority_level if candidate.seniority_level else seniority_level
                        projects = candidate.projects if candidate.projects else projects
                else:
                    logger.warning(f"Session {session_int_id} not found in DB. Falling back to simulated in-memory state.")
                    is_simulated = True
            except Exception as e:
                logger.error(f"Database connection error: {e}. Falling back to resilient simulated state.")
                is_simulated = True

        # State initialization matching LangGraph AgentState structure
        state = {
            "session_id": session_int_id,
            "candidate_id": candidate_id,
            "experience_level": experience_level,
            "skills": skills,
            "domain": domain,
            "seniority_level": seniority_level,
            "projects": projects,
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

        # Save question to DB if not simulated
        if not is_simulated:
            try:
                await interview_service.add_interviewer_question(session_int_id, stella_verbal_question)
            except Exception as e:
                logger.warning(f"Failed to record interviewer question to DB: {e}")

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

                # Resilient payload check supporting both 'type' and 'event' keys
                event_type = event.get("type") or event.get("event")

                if event_type == "answer":
                    candidate_answer = event.get("text", "")
                    logger.info(f"Received candidate answer: '{candidate_answer}' (turn {state['turn_count'] + 1})")
                    
                    # Store candidate answer in DB if not simulated
                    if not is_simulated:
                        try:
                            await interview_service.add_candidate_answer(session_int_id, candidate_answer)
                        except Exception as e:
                            logger.warning(f"Failed to record candidate answer to DB: {e}")

                    state["candidate_answer"] = candidate_answer
                    state["history"].append(("candidate", candidate_answer))

                    # 2. Run EvaluatorAgent to score answer and get dynamic feedback
                    eval_res = await evaluator_agent.run(state)
                    evaluation = eval_res["evaluation_result"]
                    state["evaluation_result"] = evaluation

                    # Save evaluation in relational DB if not simulated
                    if not is_simulated:
                        try:
                            await eval_service.evaluate_answer(
                                session_id=session_int_id,
                                question=state["interviewer_question"],
                                candidate_answer=candidate_answer
                            )
                        except Exception as e:
                            logger.warning(f"Failed to record evaluation to DB: {e}")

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
                    if not is_simulated:
                        try:
                            await interview_service.add_interviewer_question(session_int_id, stella_verbal_question)
                        except Exception as e:
                            logger.warning(f"Failed to record next question to DB: {e}")

                    state["interviewer_question"] = stella_verbal_question
                    state["history"] = voice_res["history"]

                    await websocket.send_json({
                        "type": "question",
                        "content": stella_verbal_question,
                        "turn": state["turn_count"] + 1
                    })

        except WebSocketDisconnect:
            logger.info(f"WebSocket client disconnected for session {session_id}")
            if not is_simulated:
                try:
                    await interview_service.finish_interview(session_int_id)
                except Exception as e:
                    logger.warning(f"Failed to finalize session in DB: {e}")
        except Exception as e:
            logger.error(f"WebSocket error in session {session_id}: {e}", exc_info=True)
            try:
                await websocket.close()
            except Exception:
                pass
