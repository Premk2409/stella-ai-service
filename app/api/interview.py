from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Response
from sqlalchemy.ext.asyncio import AsyncSession
from app.config.database import get_db
from app.services.interview_service import InterviewService
from app.services.transcription_service import TranscriptionService
from app.services.speech_synthesis_service import SpeechSynthesisService
from app.schemas.all_schemas import InterviewSessionResponse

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
    candidate_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Initializes a new technical interview session.
    """
    service = InterviewService(db)
    session = await service.start_interview(candidate_id=candidate_id)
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
