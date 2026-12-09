import json
from typing import List, Dict, Any
from backend.engine.llm_provider import generate_llm_content
from backend.engine.embeddings import calculate_cosine_similarity

def deduplicate_candidates(candidates: List[Dict[str, Any]], similarity_threshold: float = 0.65) -> List[Dict[str, Any]]:
    """
    Lightweight post-generation diversity filter: drops near-duplicate candidates
    based on TF-IDF cosine similarity between candidate titles & mechanisms.
    """
    unique_candidates = []
    seen_texts = []

    for cand in candidates:
        text = f"{cand.get('title', '')} {cand.get('proposed_mechanism', '')}"
        is_duplicate = False
        for prev_text in seen_texts:
            sim = calculate_cosine_similarity(text, prev_text)
            if sim >= similarity_threshold:
                is_duplicate = True
                break
        if not is_duplicate:
            seen_texts.append(text)
            unique_candidates.append(cand)

    return unique_candidates

def generate_candidates(input_description: str, domain_context: str = "project", count: int = 15) -> List[Dict[str, Any]]:
    """
    Generates candidate ideas/angles as structured JSON, strictly conditioned on user constraints:
    [{title, one_line_description, problem, proposed_mechanism}, ...]
    """
    system_prompt = (
        "You are NOVA's Senior Technical Concept Architect. "
        "Generate 15 creative, concrete, highly differentiated software engineering project concepts based on user constraints.\n\n"
        "Return ONLY a JSON array of objects with keys: title, one_line_description, problem, proposed_mechanism."
    )
    
    user_prompt = (
        f"USER CONSTRAINTS ({domain_context.upper()} MODE):\n"
        f"{input_description}\n\n"
        f"Generate {count} distinct, constraint-compliant candidate project concepts as a JSON array."
    )
    
    response_text = generate_llm_content(system_prompt, user_prompt, prompt_type="candidate generation", json_mode=True)
    
    try:
        clean_text = response_text.strip()
        if "```json" in clean_text:
            clean_text = clean_text.split("```json")[1].split("```")[0].strip()
        elif "```" in clean_text:
            clean_text = clean_text.split("```")[1].split("```")[0].strip()
            
        candidates = json.loads(clean_text)
        if isinstance(candidates, list) and len(candidates) > 0:
            deduped = deduplicate_candidates(candidates)
            return deduped[:count]
    except Exception as e:
        print(f"[CandidateGen] JSON parse error: {e}")
        
    return []

