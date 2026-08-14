from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Response, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from app.config.database import get_db
from app.services.interview_service import InterviewService
from app.services.transcription_service import TranscriptionService
from app.services.speech_synthesis_service import SpeechSynthesisService
from app.services.resume_parser import ResumeParser
from app.agents.resume_analyzer_agent import ResumeAnalyzerAgent
from app.repositories.candidate_repository import CandidateRepository
from app.models.interview import Interview, InterviewContext, InterviewQuestionPlan
from app.schemas.all_schemas import (
    InterviewSessionCreate, 
    InterviewSessionResponse,
    InterviewCreate,
    InterviewResponse,
    InterviewContextResponse
)

router = APIRouter(prefix="/interview", tags=["Interview"])

@router.get("/speak")
async def speak_text(
    text: str
):
    """
    Synthesizes text into a playable WAV audio stream using Piper neural TTS.
    """
    try:
        tts = SpeechSynthesisService()
        audio_bytes = await tts.synthesize_text_to_bytes(text)
        return Response(content=audio_bytes, media_type="audio/wav")
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Speech synthesis failed: {str(e)}"
        )

@router.post("/transcribe")
async def transcribe_audio(
    file: UploadFile = File(...)
):
    """
    Transcribes uploaded audio file to text using faster-whisper.
    """
    try:
        audio_bytes = await file.read()
        transcriber = TranscriptionService()
        text = await transcriber.transcribe_audio_bytes(audio_bytes)
        return {"text": text}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Transcription failed: {str(e)}"
        )

@router.post("/session", response_model=InterviewSessionResponse, status_code=status.HTTP_201_CREATED)
async def create_interview_session(
    payload: InterviewSessionCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Initializes a new technical interview session and calibrates the candidate profile in the DB.
    """
    try:
        candidate_id = int(payload.candidate_id)
    except ValueError:
        candidate_id = 1

    # Clean and calibrate the candidate's skills and experience in DB based on their manual setup form submission
    candidate_repo = CandidateRepository(db)
    candidate = await candidate_repo.get_by_id(candidate_id)
    
    # Map experience string to int
    exp_str = payload.experience_level.lower()
    exp_years = 3 # default mid
    if "senior" in exp_str or "5y" in exp_str:
        exp_years = 5
    elif "junior" in exp_str or "0-2y" in exp_str:
        exp_years = 1

    if candidate:
        # Update existing candidate with chosen role and experience
        skills = list(candidate.skills) if candidate.skills else []
        if payload.role not in skills:
            skills.append(payload.role)
        candidate = await candidate_repo.update(candidate_id=candidate.id, experience=exp_years, skills=skills)
    else:
        # Create a new candidate with the chosen role and experience
        candidate = await candidate_repo.create(user_id=1, experience=exp_years, skills=[payload.role])

    # Start session with the exact resolved candidate record ID
    service = InterviewService(db)
    session = await service.start_interview(candidate_id=candidate.id)
    return InterviewSessionResponse(
        id=str(session.id),
        candidate_id=str(session.candidate_id),
        status=session.status,
        started_at=session.started_at,
        ended_at=session.ended_at
    )

@router.get("/session/{session_id}", response_model=InterviewSessionResponse)
async def get_interview_session(
    session_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Gets details of a specific interview session.
    """
    service = InterviewService(db)
    session = await service.get_session(session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Interview session {session_id} not found."
        )
    return InterviewSessionResponse(
        id=str(session.id),
        candidate_id=str(session.candidate_id),
        status=session.status,
        started_at=session.started_at,
        ended_at=session.ended_at
    )

@router.post("/create", response_model=InterviewResponse, status_code=status.HTTP_201_CREATED)
async def create_scheduled_interview(
    candidate_name: str = Form(...),
    candidate_email: str = Form(...),
    job_role: str = Form(...),
    interview_type: str = Form(...),
    experience_level: Optional[str] = Form(None),
    scheduled_date_time: str = Form(...),
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    """
    1. Parse uploaded resume to extract raw text
    2. Run ResumeAnalyzerAgent to compile custom Interview Context & Strategy
    3. Save permanently to interview, interview_context, and interview_question_plan tables
    """
    # Parse PDF/DOCX resume file
    content_bytes = await file.read()
    parser = ResumeParser()
    parsed_res = await parser.parse_pdf(content_bytes, file.filename)
    resume_text = parsed_res.get("text", "")

    # Perform advanced LLM Resume Analysis to construct context
    analyzer = ResumeAnalyzerAgent()
    context_data = await analyzer.analyze_resume(
        resume_text=resume_text,
        candidate_name=candidate_name,
        email=candidate_email,
        role=job_role,
        experience=experience_level or "3 years"
    )

    # Save to 'interview' table
    new_interview = Interview(
        candidate_name=candidate_name,
        candidate_email=candidate_email,
        job_role=job_role,
        interview_type=interview_type,
        scheduled_date_time=scheduled_date_time,
        status="SCHEDULED"
    )
    db.add(new_interview)
    await db.commit()
    await db.refresh(new_interview)

    # Extract dynamic parts for 'interview_context' table
    strategy = context_data.get("interview_strategy", {})
    distribution = strategy.get("question_distribution", {})
    focus_areas = strategy.get("focus_areas", [])

    # Map question_plan into Category count list
    plan_list = []
    total_q = 0
    for topic, pct in distribution.items():
        # Calculate topic weight out of total ~15 questions
        q_count = max(1, round((pct / 100.0) * 15))
        total_q += q_count
        plan_list.append({
            "category": topic,
            "question_count": q_count,
            "difficulty": strategy.get("difficulty_level", "Senior")
        })

    # Save to 'interview_context' table
    new_context = InterviewContext(
        interview_id=new_interview.id,
        candidate_profile={
            "name": candidate_name,
            "role": job_role,
            "experience": experience_level or "3 years",
            "skills": context_data.get("technical_skills", []),
            "seniority": context_data.get("seniority", "Senior")
        },
        technical_skills=context_data.get("technical_skills", []),
        projects=context_data.get("projects", []),
        interview_strategy=strategy,
        question_plan=plan_list
    )
    db.add(new_context)

    # Save details in 'interview_question_plan' helper table
    for plan in plan_list:
        db_plan = InterviewQuestionPlan(
            interview_id=new_interview.id,
            category=plan["category"],
            question_count=plan["question_count"],
            difficulty=plan["difficulty"]
        )
        db.add(db_plan)

    await db.commit()
    return InterviewResponse(
        id=new_interview.id,
        candidate_name=new_interview.candidate_name,
        candidate_email=new_interview.candidate_email,
        job_role=new_interview.job_role,
        interview_type=new_interview.interview_type,
        scheduled_date_time=new_interview.scheduled_date_time,
        status=new_interview.status,
        skills=new_context.technical_skills
    )

@router.get("/scheduled", response_model=List[InterviewResponse])
async def list_scheduled_interviews(
    db: AsyncSession = Depends(get_db)
):
    """
    Returns all created technical interviews.
    """
    result = await db.execute(select(Interview).order_by(Interview.id.desc()))
    interviews = result.scalars().all()
    return [
        InterviewResponse(
            id=i.id,
            candidate_name=i.candidate_name,
            candidate_email=i.candidate_email,
            resume_id=i.resume_id,
            job_role=i.job_role,
            interview_type=i.interview_type,
            scheduled_date_time=i.scheduled_date_time,
            status=i.status,
            skills=i.context.technical_skills if i.context else []
        )
        for i in interviews
    ]

@router.get("/{interview_id}/context", response_model=InterviewContextResponse)
async def get_interview_context(
    interview_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Loads saved candidate intelligence profiles, resume details, and custom interview strategies.
    """
    result = await db.execute(select(InterviewContext).filter(InterviewContext.interview_id == interview_id))
    ctx = result.scalars().first()
    if not ctx:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Interview context for ID {interview_id} not found."
        )
    return InterviewContextResponse(
        interview_id=ctx.interview_id,
        candidate_profile=ctx.candidate_profile,
        technical_skills=ctx.technical_skills,
        projects=ctx.projects,
        interview_strategy=ctx.interview_strategy,
        question_plan=ctx.question_plan
    )

@router.post("/{interview_id}/complete")
async def complete_interview(
    interview_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Finalizes the interview, triggers the full LLM EvaluationAgent report build, 
    and saves permanently to SQL.
    """
    from app.agents.evaluation_agent import EvaluationAgent
    from app.models.interview import InterviewReport, InterviewConversation
    
    # 1. Fetch Interview details
    result = await db.execute(select(Interview).filter(Interview.id == interview_id))
    interview = result.scalars().first()
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")
        
    # 2. Fetch Interview Context
    ctx_result = await db.execute(select(InterviewContext).filter(InterviewContext.interview_id == interview_id))
    ctx = ctx_result.scalars().first()
    if not ctx:
        raise HTTPException(status_code=404, detail="Context not found")

    # 3. Load conversations sequence
    conv_result = await db.execute(select(InterviewConversation).filter(InterviewConversation.interview_id == interview_id).order_by(InterviewConversation.sequence_number))
    conversations = conv_result.scalars().all()

    # Formulate QAs from conversations
    QAs = []
    current_q = ""
    for c in conversations:
        if c.speaker == "AI":
            current_q = c.message
        elif c.speaker == "Candidate" and current_q:
            QAs.append({
                "question": current_q,
                "answer": c.message
            })

    # 4. Trigger deep LLM scorecard evaluation
    agent = EvaluationAgent()
    eval_report = await agent.evaluate_interview(
        candidate_profile=ctx.candidate_profile,
        technical_skills=ctx.technical_skills,
        projects=ctx.projects,
        QAs=QAs
    )

    # 5. Save Scorecard permanently to interview_report table
    new_report = InterviewReport(
        interview_id=interview_id,
        summary=eval_report.get("summary", "Complete assessment compiled."),
        technical_score=eval_report.get("scores", {}).get("technical_score", 80),
        communication_score=eval_report.get("scores", {}).get("communication_score", 80),
        problem_solving_score=eval_report.get("scores", {}).get("problem_solving_score", 80),
        overall_score=eval_report.get("scores", {}).get("overall_score", 80),
        skill_analysis=eval_report.get("skill_analysis", []),
        strengths=eval_report.get("strengths", []),
        weakness=eval_report.get("weakness", []),
        recommendation=eval_report.get("recommendation", "Consider for hire")
    )
    db.add(new_report)
    interview.status = "COMPLETED"
    await db.commit()

    return eval_report

@router.get("/history", response_model=List[InterviewResponse])
async def list_completed_interviews(
    db: AsyncSession = Depends(get_db)
):
    """
    Returns all completed technical interviews.
    """
    result = await db.execute(select(Interview).filter(Interview.status == "COMPLETED").order_by(Interview.id.desc()))
    interviews = result.scalars().all()
    return [
        InterviewResponse(
            id=i.id,
            candidate_name=i.candidate_name,
            candidate_email=i.candidate_email,
            resume_id=i.resume_id,
            job_role=i.job_role,
            interview_type=i.interview_type,
            scheduled_date_time=i.scheduled_date_time,
            status=i.status,
            skills=i.context.technical_skills if i.context else []
        )
        for i in interviews
    ]

@router.get("/{interview_id}/report")
async def get_interview_report(
    interview_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Returns complete scorecard evaluation report.
    """
    from app.models.interview import InterviewReport
    result = await db.execute(select(InterviewReport).filter(InterviewReport.interview_id == interview_id))
    report = result.scalars().first()
    if not report:
        raise HTTPException(status_code=404, detail="Scorecard report not compiled or found.")
        
    return {
        "summary": report.summary,
        "scores": {
            "technical_score": report.technical_score,
            "communication_score": report.communication_score,
            "problem_solving_score": report.problem_solving_score,
            "overall_score": report.overall_score
        },
        "skill_analysis": report.skill_analysis,
        "strengths": report.strengths,
        "weakness": report.weakness,
        "recommendation": report.recommendation
    }

@router.get("/{interview_id}/conversation")
async def get_interview_conversation(
    interview_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Returns complete transcript sequence.
    """
    from app.models.interview import InterviewConversation
    result = await db.execute(select(InterviewConversation).filter(InterviewConversation.interview_id == interview_id).order_by(InterviewConversation.sequence_number))
    conversations = result.scalars().all()
    return [
        {
            "sequence_number": c.sequence_number,
            "speaker": c.speaker,
            "message": c.message,
            "timestamp": c.timestamp.isoformat(),
            "evaluation": c.evaluation
        }
        for c in conversations
    ]
