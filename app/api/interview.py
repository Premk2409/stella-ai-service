from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Response
from sqlalchemy.ext.asyncio import AsyncSession
from app.config.database import get_db
from app.services.interview_service import InterviewService
from app.services.transcription_service import TranscriptionService
from app.services.speech_synthesis_service import SpeechSynthesisService
from app.repositories.candidate_repository import CandidateRepository
from app.schemas.all_schemas import InterviewSessionCreate, InterviewSessionResponse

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
