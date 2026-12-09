import os
import tempfile
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any

from backend.config import settings, update_settings
from backend.engine.calibration import run_calibration_suite
from backend.engine.adversarial import run_adversarial_challenge
from backend.modules.project import process_project_pipeline
from backend.modules.hack import process_hack_pipeline
from backend.modules.pitch import process_pitch_pipeline, create_pptx_file
from backend.modules.resume import process_resume_audit, extract_text_from_pdf, extract_text_from_docx
from backend.modules.idea import process_idea_analysis

app = FastAPI(
    title="NOVA Intelligence Engine API",
    description="Backend services for NOVA Idea Analyzer, Project, Hack, Pitch, and Resume differentiation",
    version="1.0.0"
)

# Enable CORS for local Vite frontend
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SettingsPayload(BaseModel):
    anthropic_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None
    gemini_api_key: Optional[str] = None
    serper_api_key: Optional[str] = None
    tavily_api_key: Optional[str] = None
    github_token: Optional[str] = None
    provider_preference: Optional[str] = "auto"

class IdeaPayload(BaseModel):
    idea_text: str
    target_users: Optional[str] = ""
    skills: Optional[str] = ""
    team_size: Optional[str] = ""
    timeline: Optional[str] = ""
    goals: Optional[str] = ""

class ProjectPayload(BaseModel):
    idea_domain_theme: str = ""
    skills: str
    team_size: str = "1 person"
    timeline: str = "2 weeks"
    goals: str = "portfolio"
    avoid: str = ""
    
class HackPayload(BaseModel):
    mode: str = "paste" # "paste" or "open"
    problem_text: str = ""
    domain: str = "AI"
    constraints: Dict[str, Any] = {}

class PitchPayload(BaseModel):
    competition: str = "Global AI Hackathon"
    domain: str = "Artificial Intelligence"
    team_size: str = "4 members"
    team_members: str = "Aarav, Riya, Karan, Meera"
    color_theme: str = "dark"
    slide_count: int = 10
    focus: str = "technical"
    project_name: str = ""

class PitchExportPayload(BaseModel):
    project_name: str
    slides: list
    team_members: Optional[str] = "Aarav, Riya, Karan, Meera"
    color_theme: Optional[str] = "dark"
    competition: Optional[str] = "Global AI Innovation Challenge"
    domain: Optional[str] = "Artificial Intelligence"

class ResumePayload(BaseModel):
    resume_text: str
    target_role: str = "Software Engineer"

class ChallengePayload(BaseModel):
    candidate: Dict[str, Any]
    gap_analysis: Dict[str, Any]
    evidence: list = []

@app.get("/")
def read_root():
    return {
        "status": "online",
        "service": "NOVA Intelligence Engine",
        "version": "1.0.0",
        "provider": "local_offline"
    }

@app.get("/api/settings")
def get_current_settings():
    return {
        "provider_preference": settings.llm_provider,
        "has_anthropic_key": bool(settings.anthropic_api_key),
        "has_openai_key": bool(settings.openai_api_key),
        "has_gemini_key": bool(settings.gemini_api_key),
        "has_serper_key": bool(settings.serper_api_key),
        "has_tavily_key": bool(settings.tavily_api_key),
        "has_github_token": bool(settings.github_token)
    }

@app.get("/api/health/providers")
def api_provider_health():
    """Development-safe health endpoint reporting status of active Gemini LLM provider without exposing keys."""
    active_llm = settings.llm_provider
    
    web_provider = "duckduckgo (live)"
    if settings.serper_api_key:
        web_provider = "serper"
    elif settings.tavily_api_key:
        web_provider = "tavily"
        
    has_llm_configured = bool(settings.gemini_api_key)

    return {
        "status": "ok",
        "llm": {
            "preference": settings.provider_preference,
            "active_provider": active_llm,
            "configured": has_llm_configured,
            "has_gemini_key": bool(settings.gemini_api_key),
            "has_openai_key": bool(settings.openai_api_key),
            "has_anthropic_key": bool(settings.anthropic_api_key)
        },
        "web_search": {
            "active_provider": web_provider,
            "configured": True,
            "has_serper_key": bool(settings.serper_api_key),
            "has_tavily_key": bool(settings.tavily_api_key)
        },
        "github": {
            "active_provider": "github_rest_api",
            "configured": True,
            "has_token": bool(settings.github_token)
        },
        "embeddings": {
            "provider": "scikit-learn tfidf cosine similarity",
            "configured": True
        }
    }


@app.post("/api/settings")
def save_settings(payload: SettingsPayload):
    updated = update_settings(payload.model_dump())
    return {"status": "updated", "provider_preference": updated.provider_preference}

@app.get("/api/calibration/run")
def api_run_calibration():
    """Runs Section 2.7 Core Engine 10-Benchmark Calibration Suite."""
    report = run_calibration_suite()
    return report

@app.post("/api/idea/analyze")
def api_idea_analyze(payload: IdeaPayload):
    """NOVA Idea Analyzer pipeline: research, compare, critique & differentiate."""
    if not payload.idea_text or len(payload.idea_text.strip()) < 3:
        raise HTTPException(status_code=400, detail="Idea text must be provided.")
    return process_idea_analysis(
        idea_text=payload.idea_text,
        target_users=payload.target_users,
        skills=payload.skills,
        team_size=payload.team_size,
        timeline=payload.timeline,
        goals=payload.goals
    )

@app.post("/api/project/process")
def api_project_process(payload: ProjectPayload):
    """NOVA Project workflow."""
    return process_project_pipeline(
        skills=payload.skills,
        team_size=payload.team_size,
        timeline=payload.timeline,
        goals=payload.goals,
        avoid=payload.avoid,
        idea_domain_theme=payload.idea_domain_theme
    )

@app.post("/api/hack/process")
def api_hack_process(payload: HackPayload):
    """NOVA Hack workflow."""
    return process_hack_pipeline(
        mode=payload.mode,
        problem_text=payload.problem_text,
        domain=payload.domain,
        constraints=payload.constraints
    )

@app.post("/api/pitch/process")
def api_pitch_process(payload: PitchPayload):
    """NOVA Pitch workflow with exact slide count generation."""
    return process_pitch_pipeline(
        competition=payload.competition,
        domain=payload.domain,
        team_size=payload.team_size,
        team_members=payload.team_members,
        color_theme=payload.color_theme,
        slide_count=payload.slide_count,
        focus=payload.focus,
        project_name=payload.project_name
    )

@app.post("/api/pitch/export-pptx")
def api_pitch_export(payload: PitchExportPayload):
    """Generates downloadable PPTX presentation file."""
    temp_dir = tempfile.gettempdir()
    filepath = os.path.join(temp_dir, f"NOVA_Pitch_{payload.project_name.replace(' ', '_')}.pptx")
    create_pptx_file(
        project_title=payload.project_name,
        slides=payload.slides,
        output_filepath=filepath,
        team_members=payload.team_members or "Project Team",
        color_theme=payload.color_theme or "dark",
        competition=payload.competition or "Global AI Innovation Challenge",
        domain=payload.domain or "Artificial Intelligence"
    )
    return FileResponse(filepath, filename=f"NOVA_Pitch_{payload.project_name.replace(' ', '_')}.pptx")

@app.post("/api/resume/audit")
def api_resume_audit(payload: ResumePayload):
    """NOVA Resume genericness audit."""
    return process_resume_audit(payload.resume_text, payload.target_role)

@app.post("/api/resume/upload")
async def api_resume_upload(file: UploadFile = File(...), target_role: str = Form("Software Engineer")):
    """Upload PDF or DOCX resume for audit."""
    content = await file.read()
    filename = file.filename.lower()
    
    if filename.endswith(".pdf"):
        extracted = extract_text_from_pdf(content)
    elif filename.endswith(".docx"):
        extracted = extract_text_from_docx(content)
    else:
        extracted = content.decode("utf-8", errors="ignore")
        
    return process_resume_audit(extracted, target_role)

@app.post("/api/adversarial/challenge")
def api_adversarial_challenge(payload: ChallengePayload):
    """Triggers Section 2.6 Adversarial Challenge on any survivor idea."""
    return run_adversarial_challenge(payload.candidate, payload.gap_analysis, payload.evidence)
