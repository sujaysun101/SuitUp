import logging
import os

from dotenv import load_dotenv
from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import uvicorn

logger = logging.getLogger(__name__)
MAX_RESUME_BYTES = 10 * 1024 * 1024  # 10 MB limit matching /api/supported-formats
ALLOWED_RESUME_EXTENSIONS = (".pdf", ".docx", ".doc")

# Load environment variables
load_dotenv()

# Import our custom modules
from services.resume_parser import ResumeParser
from services.job_analyzer import JobAnalyzer
from services.ai_service import AIService
from services.keyword_extractor import KeywordExtractor
from models.schemas import (
    JobPostingRequest,
    ResumeAnalysisResponse,
    TailoringSuggestionsResponse,
    KeywordExtractionResponse
)



from routes_job import router as job_router
from routes_google import router as google_router
from routes_llm import router as llm_router
from routes_docs import router as docs_router
from routes.onboarding import router as onboarding_router

app = FastAPI(
    title="Resume Tailor API",
    description="AI-powered resume tailoring and job analysis API",
    version="1.0.0"
)

# CORS middleware for Chrome/Firefox extensions and configured web origins
ALLOWED_WEB_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_WEB_ORIGINS,
    allow_origin_regex=r"^(chrome|moz)-extension://[a-z0-9-]+$",
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

# Register routers
app.include_router(job_router)
app.include_router(google_router)
app.include_router(llm_router)
app.include_router(docs_router)
app.include_router(onboarding_router)
# Initialize services
resume_parser = ResumeParser()
job_analyzer = JobAnalyzer()
ai_service = AIService()
keyword_extractor = KeywordExtractor()

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Resume Tailor API is running", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "services": {
            "resume_parser": "active",
            "job_analyzer": "active",
            "ai_service": "active",
            "keyword_extractor": "active"
        }
    }

@app.post("/api/parse-resume", response_model=Dict[str, Any])
async def parse_resume(file: UploadFile = File(...)):
    """Parse uploaded resume file (PDF, DOCX)"""
    try:
        filename = (file.filename or "").strip()
        if not filename.lower().endswith(ALLOWED_RESUME_EXTENSIONS):
            raise HTTPException(status_code=400, detail="Only PDF and DOCX files are supported")

        content = await file.read(MAX_RESUME_BYTES + 1)
        if len(content) > MAX_RESUME_BYTES:
            raise HTTPException(status_code=413, detail="Resume file exceeds 10 MB limit")

        parsed_data = await resume_parser.parse_resume(content, filename)

        return {
            "success": True,
            "data": parsed_data,
            "filename": filename
        }
    except HTTPException:
        raise
    except Exception:
        logger.exception("Resume parsing failed")
        raise HTTPException(status_code=500, detail="Resume parsing failed")

@app.post("/api/analyze-job", response_model=ResumeAnalysisResponse)
async def analyze_job_posting(request: JobPostingRequest):
    """Analyze job posting and extract key requirements"""
    try:
        analysis = await job_analyzer.analyze_job_posting(
            title=request.title,
            company=request.company,
            description=request.description,
            location=request.location
        )
        
        return ResumeAnalysisResponse(
            success=True,
            analysis=analysis
        )
    except HTTPException:
        raise
    except Exception:
        logger.exception("Job analysis failed")
        raise HTTPException(status_code=500, detail="Job analysis failed")

@app.post("/api/extract-keywords", response_model=KeywordExtractionResponse)
async def extract_keywords(request: JobPostingRequest):
    """Extract keywords and skills from job posting"""
    try:
        keywords = await keyword_extractor.extract_keywords(request.description)
        skills = await keyword_extractor.extract_skills(request.description)
        
        return KeywordExtractionResponse(
            success=True,
            keywords=keywords,
            skills=skills,
            job_title=request.title
        )
    except HTTPException:
        raise
    except Exception:
        logger.exception("Keyword extraction failed")
        raise HTTPException(status_code=500, detail="Keyword extraction failed")

@app.post("/api/tailor-resume", response_model=TailoringSuggestionsResponse)
async def tailor_resume(
    job_request: JobPostingRequest,
    resume_file: UploadFile = File(...)
):
    """Generate AI-powered resume tailoring suggestions"""
    try:
        filename = (resume_file.filename or "").strip()
        if not filename.lower().endswith(ALLOWED_RESUME_EXTENSIONS):
            raise HTTPException(status_code=400, detail="Only PDF and DOCX files are supported")
        resume_content = await resume_file.read(MAX_RESUME_BYTES + 1)
        if len(resume_content) > MAX_RESUME_BYTES:
            raise HTTPException(status_code=413, detail="Resume file exceeds 10 MB limit")
        parsed_resume = await resume_parser.parse_resume(resume_content, filename)
        
        # Analyze job
        job_analysis = await job_analyzer.analyze_job_posting(
            title=job_request.title,
            company=job_request.company,
            description=job_request.description,
            location=job_request.location
        )
        
        # Generate AI suggestions
        suggestions = await ai_service.generate_tailoring_suggestions(
            resume_data=parsed_resume,
            job_analysis=job_analysis
        )
        
        return TailoringSuggestionsResponse(
            success=True,
            suggestions=suggestions,
            job_match_score=suggestions.get("match_score", 0),
            priority_changes=suggestions.get("priority_changes", [])
        )
    except HTTPException:
        raise
    except Exception:
        logger.exception("Resume tailoring failed")
        raise HTTPException(status_code=500, detail="Resume tailoring failed")

@app.post("/api/optimize-resume-text")
async def optimize_resume_text(request: Dict[str, Any]):
    """Optimize specific resume text sections using AI"""
    try:
        section_type = request.get("section_type")  # e.g., "summary", "experience", "skills"
        original_text = request.get("text")
        job_context = request.get("job_context", {})
        
        optimized_text = await ai_service.optimize_text_section(
            text=original_text,
            section_type=section_type,
            job_context=job_context
        )
        
        return {
            "success": True,
            "original_text": original_text,
            "optimized_text": optimized_text,
            "section_type": section_type
        }
    except HTTPException:
        raise
    except Exception:
        logger.exception("Text optimization failed")
        raise HTTPException(status_code=500, detail="Text optimization failed")

@app.get("/api/supported-formats")
async def get_supported_formats():
    """Get list of supported resume file formats"""
    return {
        "formats": [
            {"extension": "pdf", "description": "Portable Document Format"},
            {"extension": "docx", "description": "Microsoft Word Document"},
            {"extension": "doc", "description": "Microsoft Word Document (Legacy)"}
        ],
        "max_file_size": "10MB"
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
