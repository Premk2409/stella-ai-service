from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.config.database import get_db
from app.services.resume_parser import ResumeParser
from app.services.embedding_service import EmbeddingService
from app.repositories.resume_repository import ResumeRepository
from app.repositories.candidate_repository import CandidateRepository
from app.schemas.all_schemas import ResumeResponse

router = APIRouter(prefix="/resume", tags=["Resume"])

resume_parser = ResumeParser()
embedding_service = EmbeddingService()

@router.post("/upload", response_model=ResumeResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    candidate_id: int,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Handles PDF/DOCX resume uploads: Extracts text -> Extracts skills -> Generates Vector Embeddings -> Saves in pgvector.
    """
    filename_lower = file.filename.lower()
    if not any(filename_lower.endswith(ext) for ext in [".pdf", ".txt", ".docx", ".doc"]):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file format. Please upload PDF, TXT, or DOCX/DOC."
        )

    # Read binary file content
    content_bytes = await file.read()
    
    # 1. Parse resume content
    parsed_resume = await resume_parser.parse_pdf(content_bytes, file.filename)
    
    # 2. Check Candidate exists: if not create one, otherwise update their skills and experience level in the DB
    candidate_repo = CandidateRepository(db)
    candidate = await candidate_repo.get_by_id(candidate_id)
    if not candidate:
        # Generate candidate as placeholder
        candidate = await candidate_repo.create(
            user_id=1, # Default user ID
            experience=parsed_resume["experience_years"],
            skills=parsed_resume["extracted_skills"],
            domain=parsed_resume.get("domain"),
            seniority_level=parsed_resume.get("seniority_level"),
            projects=parsed_resume.get("projects")
        )
    else:
        # Update existing candidate's experience and skills so the live interview matches the uploaded CV
        candidate = await candidate_repo.update(
            candidate_id=candidate.id,
            experience=parsed_resume["experience_years"],
            skills=parsed_resume["extracted_skills"],
            domain=parsed_resume.get("domain"),
            seniority_level=parsed_resume.get("seniority_level"),
            projects=parsed_resume.get("projects")
        )

    # 3. Generate Vector Embeddings
    vector_embeddings = await embedding_service.get_embedding(parsed_resume["text"])

    # 4. Store in pgvector DB
    resume_repo = ResumeRepository(db)
    resume_model = await resume_repo.create(
        candidate_id=candidate.id,
        file_name=file.filename,
        content=parsed_resume["text"],
        embedding=vector_embeddings
    )

    return ResumeResponse(
        id=str(resume_model.id),
        candidate_id=str(resume_model.candidate_id),
        file_name=resume_model.file_name,
        extracted_skills=parsed_resume["extracted_skills"],
        confidence_score=parsed_resume["confidence_score"],
        name=parsed_resume.get("name"),
        email=parsed_resume.get("email"),
        role=parsed_resume.get("role"),
        experience_years=parsed_resume.get("experience_years"),
        domain=parsed_resume.get("domain"),
        seniority_level=parsed_resume.get("seniority_level"),
        projects=parsed_resume.get("projects")
    )
