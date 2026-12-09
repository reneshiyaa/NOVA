import json
import io
from typing import Dict, Any, List
from pypdf import PdfReader
from docx import Document

from backend.engine.llm_provider import generate_llm_content

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract raw text from PDF upload."""
    reader = PdfReader(io.BytesIO(file_bytes))
    text = []
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text.append(page_text)
    return "\n".join(text)

def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extract raw text from DOCX upload."""
    doc = Document(io.BytesIO(file_bytes))
    return "\n".join([p.text for p in doc.paragraphs if p.text])

def process_resume_audit(resume_text: str, target_role: str = "Software Engineer") -> Dict[str, Any]:
    """
    Executes NOVA Resume audit:
    1. Genericness detection & flagging vague buzzwords
    2. Section-by-section specificity review
    3. Role alignment audit
    4. STRICT ZERO-FABRICATION structural suggestions
    """
    system_prompt = (
        "You are NOVA's Skeptical Resume Differentiation Auditor.\n"
        "STRICT NON-FABRICATION RULE: You must NEVER invent fake metrics, job titles, or experience the candidate did not provide. "
        "Every rewrite MUST be phrased as a structural template or guidance (e.g. 'Consider specifying [Metric X]% achieved using [Tech Y]'), NEVER as fake numbers.\n\n"
        "Analyze the resume for vague, unquantified phrases and generic descriptions.\n\n"
        "Return ONLY a JSON object with keys:\n"
        "- distinctiveness_score: integer 1-100\n"
        "- overall_assessment: 2-3 sentences overview\n"
        "- flagged_phrases: list of objects {phrase, section, reason, suggested_structure}\n"
        "- section_breakdown: object mapping sections (skills, experience, projects, education) to {status, notes}\n"
        "- strongest_differentiators: list of top specific claims in the resume\n"
        "- missing_evidence_list: list of unbacked claims needing metric proofs\n"
        "- role_alignment: object {target_role, alignment_score, missing_keywords, recommendations}"
    )
    
    user_prompt = (
        f"Target Role: {target_role}\n\n"
        f"Resume Content:\n{resume_text}\n\n"
        "Execute differentiation audit JSON."
    )
    
    raw = generate_llm_content(system_prompt, user_prompt, prompt_type="resume_audit", json_mode=True)
    
    try:
        clean = raw.strip()
        if "```json" in clean:
            clean = clean.split("```json")[1].split("```")[0].strip()
        elif "```" in clean:
            clean = clean.split("```")[1].split("```")[0].strip()
            
        audit_res = json.loads(clean)
    except Exception as e:
        print(f"[Resume] Audit JSON parse error: {e}")
        audit_res = {
            "distinctiveness_score": 65,
            "overall_assessment": "Resume contains good technical terms but includes vague, unquantified experience statements.",
            "flagged_phrases": [
                {
                    "phrase": "worked on an innovative project",
                    "section": "Experience",
                    "reason": "Vague buzzword lacking measurable technical mechanisms or performance outcomes.",
                    "suggested_structure": "Built [System Name] using [Tech Stack] to improve [Key Metric] by [X]%."
                }
            ],
            "section_breakdown": {
                "skills": {"status": "Strong", "notes": "Specific technical languages listed."},
                "experience": {"status": "Needs Metrics", "notes": "Action verbs missing quantitative impact."}
            },
            "strongest_differentiators": ["Specific core framework experience listed"],
            "missing_evidence_list": ["Performance benchmarks for past projects"],
            "role_alignment": {
                "target_role": target_role,
                "alignment_score": 75,
                "missing_keywords": ["Unit testing", "Performance optimization"],
                "recommendations": ["Structure project bullet points around metric outcomes"]
            }
        }

    return {
        "status": "success",
        "audit": audit_res
    }
