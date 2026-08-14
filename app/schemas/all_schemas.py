from pydantic import BaseModel, EmailStr
from typing import List, Optional, Any
from datetime import datetime

class UserBase(BaseModel):
    name: str
    email: EmailStr
    role: str = "candidate"

class UserCreate(UserBase):
    pass

class UserResponse(UserBase):
    id: str
    
    class Config:
        from_attributes = True

class CandidateBase(BaseModel):
    experience: str
    skills: List[str]
    domain: Optional[str] = None
    seniority_level: Optional[str] = None
    projects: Optional[List[str]] = None

class CandidateCreate(CandidateBase):
    user_id: str

class CandidateResponse(CandidateBase):
    id: str
    user_id: str
    
    class Config:
        from_attributes = True

class ResumeResponse(BaseModel):
    id: str
    candidate_id: str
    file_name: str
    extracted_skills: List[str]
    confidence_score: float
    name: Optional[str] = None
    email: Optional[str] = None
    role: Optional[str] = None
    experience_years: Optional[int] = None
    domain: Optional[str] = None
    seniority_level: Optional[str] = None
    projects: Optional[List[str]] = None

    class Config:
        from_attributes = True

class InterviewSessionCreate(BaseModel):
    candidate_id: str
    role: str
    experience_level: str
    interview_type: str
    duration: str
    domain: Optional[str] = None
    seniority_level: Optional[str] = None
    projects: Optional[List[str]] = None

class InterviewSessionResponse(BaseModel):
    id: str
    candidate_id: str
    status: str
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class EvaluationBase(BaseModel):
    session_id: str
    technical_score: int
    communication_score: int
    feedback: Any

class EvaluationCreate(EvaluationBase):
    pass

class EvaluationResponse(EvaluationBase):
    id: str

    class Config:
        from_attributes = True

class InterviewCreate(BaseModel):
    candidate_name: str
    candidate_email: str
    resume_id: Optional[int] = None
    job_role: str
    interview_type: str
    scheduled_date_time: str

class InterviewResponse(BaseModel):
    id: int
    candidate_name: str
    candidate_email: str
    resume_id: Optional[int] = None
    job_role: str
    interview_type: str
    scheduled_date_time: str
    status: str
    skills: List[str] = []

    class Config:
        from_attributes = True

class InterviewContextResponse(BaseModel):
    interview_id: int
    candidate_profile: Any
    technical_skills: Any
    projects: Any
    interview_strategy: Any
    question_plan: Any

    class Config:
        from_attributes = True

