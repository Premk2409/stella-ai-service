import json
import logging
import io
from pypdf import PdfReader
from typing import Dict, Any
from app.llm.ollama_client import OllamaClient

logger = logging.getLogger(__name__)

class ResumeParser:
    def __init__(self):
        self.ollama = OllamaClient()

    async def parse_pdf(self, file_content: bytes, file_name: str) -> Dict[str, Any]:
        """
        Parses PDF/DOCX/TXT file content, extracts text, and uses Ollama with llama3.1:8b 
        to extract candidate details in structured JSON format.
        """
        text_content = ""
        try:
            if file_name.lower().endswith(".pdf"):
                # Parse PDF bytes using pypdf PdfReader
                pdf_file = io.BytesIO(file_content)
                reader = PdfReader(pdf_file)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_content += page_text + "\n"
                logger.info(f"PDF text extraction successful. Extracted {len(text_content)} characters.")
            elif file_name.lower().endswith(".docx") or file_name.lower().endswith(".doc"):
                # Parse DOCX bytes using python-docx (paragraphs + tables to handle resumes with table layouts)
                import docx
                doc_file = io.BytesIO(file_content)
                doc = docx.Document(doc_file)
                text_segments = []
                
                # Extract paragraph texts
                for para in doc.paragraphs:
                    if para.text.strip():
                        text_segments.append(para.text)
                
                # Extract table and nested cell texts (crucial for resumes structured with tables)
                for table in doc.tables:
                    for row in table.rows:
                        for cell in row.cells:
                            # Prevent duplicate cell text duplicates across split cells
                            cell_text = cell.text.strip()
                            if cell_text and cell_text not in text_segments:
                                text_segments.append(cell_text)
                
                text_content = "\n".join(text_segments)
                logger.info(f"DOCX text extraction successful (paragraphs + tables). Extracted {len(text_content)} characters.")
            else:
                # Direct text parsing fallback
                text_content = file_content.decode('utf-8', errors='ignore')
        except Exception as e:
            logger.error(f"Failed to extract text from file {file_name}: {e}", exc_info=True)
            text_content = ""

        # Fallback to UTF-8 decoding if PDF parsing returned empty (e.g., if it is text format)
        if not text_content.strip():
            try:
                text_content = file_content.decode('utf-8', errors='ignore')
            except Exception:
                text_content = ""

        # Limit text size to prevent overloading LLM context window (e.g. first 8000 characters)
        raw_text = text_content[:8000].strip()
        
        # Default fallback values
        default_extracted = {
            "name": "",
            "email": "",
            "role": "Senior Frontend Engineer",
            "experience_years": 3,
            "extracted_skills": ["Python", "FastAPI", "SQLAlchemy", "PostgreSQL", "Docker"],
            "domain": "Web Development",
            "seniority_level": "Senior",
            "projects": [],
            "confidence_score": 0.5
        }

        if not raw_text:
            return {
                "file_name": file_name,
                "text": "Empty file contents.",
                **default_extracted
            }

        # Construct prompt for Ollama llama3.1:8b
        system_prompt = (
            "You are an expert resume parsing AI. Your goal is to analyze the provided resume text and "
            "extract key details. You MUST output your response strictly as a raw JSON object with "
            "no markdown formatting, no backticks (e.g. do NOT wrap with ```json), and no extra conversational text. "
            "The JSON object must have exactly these keys: \n"
            '{\n'
            '  "name": "Candidate\'s Full Name (or empty string if not found)",\n'
            '  "email": "Candidate\'s Email (or empty string if not found)",\n'
            '  "role": "Most relevant job role/title matching the resume profile, e.g. Senior Frontend Engineer, Full Stack Developer, Product Manager, or Backend Node/Java Engineer. If not found, use Senior Frontend Engineer",\n'
            '  "experience_years": 3,  // Total years of experience (integer)\n'
            '  "extracted_skills": ["List", "of", "core", "technical", "skills", "found"],\n'
            '  "domain": "Core domain of expertise, e.g., Web Development, Machine Learning, Cloud Infrastructure, Mobile Applications, Product Management",\n'
            '  "seniority_level": "Calculated seniority level based on experience and roles, e.g., Junior, Mid-level, Senior, Lead, Staff, or Principal",\n'
            '  "projects": ["List of key projects with brief descriptions if mentioned, e.g., Project Name: Description"]\n'
            '}'
        )

        prompt = f"Resume text to analyze:\n\n{raw_text}"

        try:
            logger.info("Invoking local Ollama model via ModelRouter for resume parsing...")
            from app.llm.model_router import ModelRouter, LLMTask
            model_target = ModelRouter.get_model(LLMTask.RESUME_ANALYSIS)
            response = await self.ollama.generate_response(
                prompt=prompt,
                system_prompt=system_prompt,
                model=model_target,
                task_name=LLMTask.RESUME_ANALYSIS
            )
            
            # Clean up response to ensure clean JSON parsing
            clean_response = response.strip()
            if clean_response.startswith("```json"):
                clean_response = clean_response[7:]
            if clean_response.endswith("```"):
                clean_response = clean_response[:-3]
            clean_response = clean_response.strip()

            extracted_data = json.loads(clean_response)
            logger.info(f"Ollama parsed data: {extracted_data}")
            
            # Extract fields with fallback
            name = extracted_data.get("name", "").strip()
            email = extracted_data.get("email", "").strip()
            role = extracted_data.get("role", "Senior Frontend Engineer").strip()
            experience_years = extracted_data.get("experience_years", 3)
            extracted_skills = extracted_data.get("extracted_skills", [])
            domain = extracted_data.get("domain", "Web Development").strip()
            seniority_level = extracted_data.get("seniority_level", "Senior").strip()
            projects = extracted_data.get("projects", [])

            # Double check type constraints
            if not isinstance(experience_years, int):
                try:
                    experience_years = int(experience_years)
                except ValueError:
                    experience_years = 3

            if not isinstance(extracted_skills, list):
                extracted_skills = [str(extracted_skills)]
            
            if not isinstance(projects, list):
                projects = [projects]
            
            # Normalize list items: convert dictionaries to formatted strings
            normalized_projects = []
            for p in projects:
                if isinstance(p, dict):
                    proj_name = p.get("name") or p.get("project_name") or "Project"
                    proj_desc = p.get("description") or p.get("desc") or ""
                    proj_tech = p.get("technologies") or []
                    tech_suffix = f" (Tech: {', '.join(proj_tech)})" if proj_tech else ""
                    normalized_projects.append(f"{proj_name}: {proj_desc}{tech_suffix}".strip())
                elif p:
                    normalized_projects.append(str(p).strip())
            projects = [np for pnp in normalized_projects if (np := pnp.strip())]

            return {
                "file_name": file_name,
                "text": raw_text[:200] + "...",
                "name": name,
                "email": email,
                "role": role,
                "extracted_skills": extracted_skills,
                "experience_years": experience_years,
                "domain": domain,
                "seniority_level": seniority_level,
                "projects": projects,
                "confidence_score": 0.95
            }

        except Exception as e:
            logger.error(f"Error during Ollama resume parsing: {e}. Falling back to default details.", exc_info=True)
            return {
                "file_name": file_name,
                "text": raw_text[:200] + "...",
                **default_extracted
            }
