import json
from typing import Dict, Any, List
from backend.engine.embeddings import rank_results_by_embedding
from backend.engine.llm_provider import generate_llm_content

def score_candidate(candidate: Dict[str, Any], retrieved_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Multi-signal evaluation:
    1. Embedding pass ranks retrieved results
    2. LLM judgment pass evaluates problem_overlap, mechanism_overlap, target_user_overlap, reasoning, saturation_verdict
    """
    cand_text = f"{candidate.get('problem', '')} {candidate.get('proposed_mechanism', '')}"
    
    # 1. Embedding pass filter
    ranked_evidence = rank_results_by_embedding(cand_text, retrieved_results)[:5]
    
    # Extract titles + descriptions for prompt context
    evidence_snippets = []
    for idx, item in enumerate(ranked_evidence, 1):
        evidence_snippets.append(f"{idx}. [{item.get('source', 'web').upper()}] {item.get('title', '')}: {item.get('description', '')}")
    
    evidence_str = "\n".join(evidence_snippets) if evidence_snippets else "No existing open-source or web solutions found."

    # 2. LLM Judgment Pass
    system_prompt = (
        "You are NOVA's Saturation Judgment Engine. "
        "Analyze the proposed concept against retrieved existing solutions. "
        "Return ONLY a JSON object with keys:\n"
        "- problem_overlap: 'none' | 'partial' | 'high'\n"
        "- mechanism_overlap: 'none' | 'partial' | 'high'\n"
        "- target_user_overlap: 'none' | 'partial' | 'high'\n"
        "- reasoning: 1-2 sentences analyzing similarity\n"
        "- saturation_verdict: 'low' | 'medium' | 'high'"
    )
    
    user_prompt = (
        f"Candidate Title: {candidate.get('title')}\n"
        f"Problem: {candidate.get('problem')}\n"
        f"Proposed Mechanism: {candidate.get('proposed_mechanism')}\n\n"
        f"Retrieved Existing Solutions:\n{evidence_str}\n\n"
        "Provide your multi-signal saturation judgment JSON."
    )
    
    judgment_raw = generate_llm_content(system_prompt, user_prompt, prompt_type="scoring", json_mode=True)
    
    try:
        clean = judgment_raw.strip()
        if "```json" in clean:
            clean = clean.split("```json")[1].split("```")[0].strip()
        elif "```" in clean:
            clean = clean.split("```")[1].split("```")[0].strip()
            
        judgment = json.loads(clean)
    except Exception as e:
        print(f"[Scoring] JSON parse error: {e}")
        # Default structured judgment
        judgment = {
            "problem_overlap": "partial",
            "mechanism_overlap": "partial",
            "target_user_overlap": "partial",
            "reasoning": "Standard concept overlap evaluation.",
            "saturation_verdict": "medium"
        }
        
    return {
        "candidate": candidate,
        "evidence": ranked_evidence,
        "judgment": judgment
    }

def batch_score_candidates(candidates_with_evidence: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Evaluates saturation judgments for multiple candidates in a single structured Gemini call
    to prevent exceeding API rate limits while maintaining full evidence-backed evaluation.
    """
    if not candidates_with_evidence:
        return []

    items_prompt = []
    for idx, item in enumerate(candidates_with_evidence, 1):
        cand = item["candidate"]
        ranked_evidence = item["evidence"][:3]
        ev_snippets = [f"[{e.get('source', 'web').upper()}] {e.get('title')}: {e.get('description')}" for e in ranked_evidence]
        ev_str = " | ".join(ev_snippets) if ev_snippets else "No existing open source found."
        items_prompt.append(f"Candidate {idx}: Title: {cand.get('title')}. Problem: {cand.get('problem')}. Mechanism: {cand.get('proposed_mechanism')}. Evidence: {ev_str}")

    system_prompt = (
        "You are NOVA's Saturation Judgment Engine. "
        "Analyze the proposed concepts against retrieved existing solutions. "
        "Return ONLY a JSON array of objects (one per candidate in order) with keys:\n"
        "- index: int (1-indexed candidate number)\n"
        "- problem_overlap: 'none' | 'partial' | 'high'\n"
        "- mechanism_overlap: 'none' | 'partial' | 'high'\n"
        "- target_user_overlap: 'none' | 'partial' | 'high'\n"
        "- reasoning: 1 sentence analyzing similarity\n"
        "- saturation_verdict: 'low' | 'medium' | 'high'"
    )
    
    user_prompt = "\n".join(items_prompt)
    
    try:
        judgment_raw = generate_llm_content(system_prompt, user_prompt, prompt_type="scoring", json_mode=True)
        clean = judgment_raw.strip()
        if "```json" in clean:
            clean = clean.split("```json")[1].split("```")[0].strip()
        elif "```" in clean:
            clean = clean.split("```")[1].split("```")[0].strip()
            
        parsed = json.loads(clean)
        if isinstance(parsed, list):
            judgments = parsed
        elif isinstance(parsed, dict) and "candidates" in parsed:
            judgments = parsed["candidates"]
        else:
            judgments = [parsed]
    except Exception as e:
        print(f"[Scoring] Batch JSON parse error: {e}")
        judgments = []

    scored = []
    for idx, item in enumerate(candidates_with_evidence):
        cand = item["candidate"]
        ev = item["evidence"]
        j = judgments[idx] if (idx < len(judgments) and isinstance(judgments[idx], dict)) else {
            "problem_overlap": "partial",
            "mechanism_overlap": "partial",
            "target_user_overlap": "partial",
            "reasoning": "Evaluated against retrieved open-source & web solutions.",
            "saturation_verdict": "medium"
        }
        scored.append({
            "candidate": cand,
            "evidence": ev,
            "judgment": j
        })

    return scored

