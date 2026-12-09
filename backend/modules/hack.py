import json
from typing import Dict, Any, List
from backend.engine.llm_provider import generate_llm_content
from backend.engine.candidate_gen import generate_candidates
from backend.engine.retrieval import gather_evidence_for_candidate
from backend.engine.scoring import score_candidate, batch_score_candidates
from backend.engine.filtering import filter_candidates
from backend.engine.gap_usp import generate_gap_and_usp
from backend.engine.adversarial import run_adversarial_challenge, batch_run_adversarial_and_gap

def extract_problem_statement(text: str) -> Dict[str, Any]:
    return {
        "core_ask": text[:100] if text else "Hackathon Project Concept",
        "domain": text[:50] if text else "General Tech",
        "generic_approaches": [
            "Standard CRUD web applications with generic dashboards",
            "Basic wrapper apps around cloud APIs without custom mechanisms"
        ]
    }

def process_hack_pipeline(mode: str, problem_text: str, domain: str, constraints: Dict[str, Any]) -> Dict[str, Any]:
    """
    Executes NOVA Hack workflow:
    1. Problem Extraction & Candidate Generation [1-2 Gemini Calls]
    2. Evidence Retrieval & Batch Scoring [1 Gemini Call]
    3. Saturation Filtering [0 Gemini Calls - Deterministic Python]
    4. Consolidated Survivor Gap/USP & Adversarial Evaluation [1 Gemini Call]
    TOTAL: ~3 Gemini Calls per submission.
    """
    raw_input = problem_text.strip() if mode == "paste" and problem_text.strip() else domain.strip()
    extraction = extract_problem_statement(raw_input)
    
    time_limit = constraints.get("time_available", "24 hours")
    team_size = constraints.get("team_size", "4 members")
    skills = constraints.get("skills", "Python, JavaScript")
    
    full_context = f"USER'S IDEA / DOMAIN / THEME: {raw_input}. Core Ask: {extraction['core_ask']}. Time: {time_limit}. Team: {team_size}. Skills: {skills}"
    
    # 1. Candidate Generation
    candidates = generate_candidates(full_context, domain_context="hackathon", count=15)
    
    # 2 & 3. Evidence Retrieval + Batch Scoring
    cand_with_evidence = []
    for cand in candidates:
        evidence = gather_evidence_for_candidate(cand["title"], cand.get("problem", ""), cand.get("proposed_mechanism", ""))
        cand_with_evidence.append({
            "candidate": cand,
            "evidence": evidence["all"]
        })
        
    scored_candidates = batch_score_candidates(cand_with_evidence)
    filtered = filter_candidates(scored_candidates)
    survivors = filtered["survivors"]
    
    top_survivors = survivors[:4]
    
    # 4. Consolidated Survivor Gap/USP & Adversarial Evaluation (CALL 3)
    batch_eval_results = batch_run_adversarial_and_gap(top_survivors)
    
    opportunity_cards = []
    for idx, item in enumerate(top_survivors):
        cand = item["candidate"]
        evidence_dict = item["evidence"]
        evidence_mode = evidence_dict.get("evidence_mode", "SIMULATED / OFFLINE") if isinstance(evidence_dict, dict) else "SIMULATED / OFFLINE"
        judgment = item["judgment"]
        
        eval_res = batch_eval_results[idx] if idx < len(batch_eval_results) else {}
        gap_usp = eval_res.get("gap_analysis", {})
        adv_result = eval_res.get("adversarial_evaluation", {})
        
        mvp_scope = f"Built for {time_limit}: Core {cand.get('proposed_mechanism', 'pipeline')} engine with lightweight web demo UI."
        
        opportunity_cards.append({
            "id": f"hack_{hash(cand['title']) & 0xffffff}",
            "challenge_ask": extraction["core_ask"],
            "common_predictable_approaches": extraction["generic_approaches"],
            "title": cand["title"],
            "one_line_description": cand.get("one_line_description"),
            "problem": cand.get("problem"),
            "proposed_solution": cand.get("proposed_mechanism"),
            "existing_landscape": evidence_dict,
            "gap_analysis": gap_usp,
            "evidence_mode": evidence_mode,
            "adversarial_evaluation": adv_result,
            "saturation_verdict": judgment.get("saturation_verdict", "low"),
            "mvp_scope": mvp_scope
        })

    return {
        "status": "success",
        "extraction": extraction,
        "opportunity_cards": opportunity_cards
    }

