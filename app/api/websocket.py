import json
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.config.database import AsyncSessionLocal
from app.services.interview_service import InterviewService
from app.services.evaluation_service import EvaluationService
from app.agents.graph import interview_graph

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Websocket"])

@router.websocket("/ws/interview/{session_id}")
async def websocket_interview(websocket: WebSocket, session_id: int):
    """
    WebSocket endpoint handling real-time interactive technical interview rounds.
    """
    await websocket.accept()
    logger.info(f"WebSocket client connected for session {session_id}")

    # Use a localized context async session to write changes inside WS connection
    async with AsyncSessionLocal() as db:
        interview_service = InterviewService(db)
        eval_service = EvaluationService(db)

        # 1. Send introductory question
        initial_question = "Welcome to your Stella AI interview! Could you explain the lifecycles or startup phases in an application framework you are familiar with?"
        await interview_service.add_interviewer_question(session_id, initial_question)
        
        await websocket.send_json({
            "type": "question",
            "content": initial_question
        })

        try:
            while True:
                # Wait for client's answers
                data = await websocket.receive_text()
                event = json.loads(data)

                if event.get("type") == "answer":
                    candidate_answer = event.get("text", "")
                    
                    # Store candidate answer in DB
                    await interview_service.add_candidate_answer(session_id, candidate_answer)

                    # Trigger answer evaluation logic
                    evaluation = await eval_service.evaluate_answer(
                        session_id=session_id,
                        question=initial_question, # dynamically fetched in production
                        candidate_answer=candidate_answer
                    )

                    # Stream evaluation back to candidate
                    await websocket.send_json({
                        "type": "evaluation",
                        "score": evaluation["technical_score"],
                        "feedback": evaluation["feedback"]["gaps"][0] if evaluation["feedback"]["gaps"] else "Excellent answer!"
                    })

                    # Trigger next question using LangGraph agent
                    # In a complete implementation, compile the graph and run it.
                    # inputs = {"session_id": session_id, "candidate_answer": candidate_answer}
                    # result = await interview_graph.ainvoke(inputs)
                    
                    next_question = "Excellent. Can you describe how you would design a REST API to support file uploads efficiently under high-traffic conditions?"
                    await interview_service.add_interviewer_question(session_id, next_question)

                    # Update current question tracking
                    initial_question = next_question

                    # Send next question
                    await websocket.send_json({
                        "type": "question",
                        "content": next_question
                    })

        except WebSocketDisconnect:
            logger.info(f"WebSocket client disconnected for session {session_id}")
            await interview_service.finish_interview(session_id)
        except Exception as e:
            logger.error(f"WebSocket error in session {session_id}: {e}")
            await websocket.close()
