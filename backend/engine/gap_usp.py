import json
from typing import Dict, Any, List
from backend.engine.llm_provider import generate_llm_content

def generate_gap_and_usp(candidate: Dict[str, Any], evidence: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Generates existing_approach, identified_gap, proposed_solution, and usp for a surviving candidate.
    """
    evidence_str = "\n".join([f"- {e.get('title')}: {e.get('description')}" for e in evidence]) if evidence else "None found."
    
    system_prompt = (
        "You are NOVA's Differentiation & USP Generator. "
        "Formulate a concrete, evidence-backed gap analysis and USP for the project concept. "
        "The USP MUST be a real technical mechanism difference, NOT a generic marketing tag line. "
        "Return ONLY a JSON object with keys:\n"
        "- existing_approach: 1 sentence summarizing current solutions\n"
        "- identified_gap: 1-2 sentences identifying what existing tools miss\n"
        "- proposed_solution: 1-2 sentences describing the architecture\n"
        "- usp: 1-2 sentences detailing the core technical mechanism difference"
    )
    
    user_prompt = (
        f"Concept Title: {candidate.get('title')}\n"
        f"Problem: {candidate.get('problem')}\n"
        f"Mechanism: {candidate.get('proposed_mechanism')}\n\n"
        f"Retrieved Existing Landscape:\n{evidence_str}\n\n"
        "Generate JSON gap analysis."
    )
    
    raw = generate_llm_content(system_prompt, user_prompt, prompt_type="gap_usp", json_mode=True)
    
    try:
        clean = raw.strip()
        if "```json" in clean:
            clean = clean.split("```json")[1].split("```")[0].strip()
        elif "```" in clean:
            clean = clean.split("```")[1].split("```")[0].strip()
        return json.loads(clean)
    except Exception as e:
        print(f"[GapUSP] JSON parse error: {e}")
        return {
            "existing_approach": "Current implementations rely on central server infrastructure or generic tools.",
            "identified_gap": "Lack of specialized, verifiable offline mechanisms tailored to zero-trust environments.",
            "proposed_solution": candidate.get("one_line_description", candidate.get("problem", "")),
            "usp": f"Unique architectural mechanism: {candidate.get('proposed_mechanism', 'Specialized pipeline')}"
        }
