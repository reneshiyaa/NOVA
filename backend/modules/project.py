from typing import Dict, Any, List
from backend.engine.candidate_gen import generate_candidates
from backend.engine.retrieval import gather_evidence_for_candidate
from backend.engine.scoring import score_candidate, batch_score_candidates
from backend.engine.filtering import filter_candidates
from backend.engine.gap_usp import generate_gap_and_usp
from backend.engine.adversarial import run_adversarial_challenge, batch_run_adversarial_and_gap

def process_project_pipeline(skills: str, team_size: str, timeline: str, goals: str, avoid: str = "", idea_domain_theme: str = "") -> Dict[str, Any]:
    """
    Executes NOVA Project workflow:
    1. Candidate Generation (15 candidates) [1 Gemini Call]
    2. Evidence Retrieval + Batch Scoring [1 Gemini Call]
    3. Saturation Filtering [0 Gemini Calls - Deterministic Python]
    4. Consolidated Survivor Gap/USP & Adversarial Evaluation [1 Gemini Call]
    TOTAL: 3 Gemini Calls per submission.
    """
    domain_str = idea_domain_theme.strip() if idea_domain_theme else "None specified"
    user_context = f"USER'S IDEA / DOMAIN / THEME: {domain_str}. Skills/Interests: {skills}. Team Size: {team_size}. Timeline: {timeline}. Goal: {goals}. Avoid: {avoid}"
    
    # 1. Candidate generation (CALL 1)
    candidates = generate_candidates(user_context, domain_context="project", count=15)
    
    # 2 & 3. Retrieval + Batch Scoring (CALL 2)
    cand_with_evidence = []
    for cand in candidates:
        evidence = gather_evidence_for_candidate(cand["title"], cand.get("problem", ""), cand.get("proposed_mechanism", ""))
        cand_with_evidence.append({
            "candidate": cand,
            "evidence": evidence["all"]
        })
        
    scored_candidates = batch_score_candidates(cand_with_evidence)
        
    # 4. Saturation Filtering (DETERMINISTIC PYTHON)
    filtered = filter_candidates(scored_candidates)
    survivor_items = filtered["survivors"]
    rejected_items = filtered["rejected"]
    
    # Ensure 3-5 survivors
    if len(survivor_items) < 3 and len(rejected_items) > 0:
        promoted = rejected_items.pop(0)
        survivor_items.append(promoted)
        
    top_survivors = survivor_items[:5]
    
    # 5 & 6. Consolidated Survivor Gap/USP & Adversarial Evaluation (CALL 3)
    batch_eval_results = batch_run_adversarial_and_gap(top_survivors)
    
    survivors_data = []
    for idx, item in enumerate(top_survivors):
        cand = item["candidate"]
        evidence_dict = item["evidence"]
        evidence_list = evidence_dict.get("all", []) if isinstance(evidence_dict, dict) else evidence_dict
        evidence_mode = evidence_dict.get("evidence_mode", "SIMULATED / OFFLINE") if isinstance(evidence_dict, dict) else "SIMULATED / OFFLINE"
        judgment = item["judgment"]
        
        eval_res = batch_eval_results[idx] if idx < len(batch_eval_results) else {}
        gap_usp = eval_res.get("gap_analysis", {})
        adv_result = eval_res.get("adversarial_evaluation", {})
        
        # 7. DYNAMIC FEASIBILITY & Survival score calculation
        sat_verdict = judgment.get("saturation_verdict", "low")
        novelty_score = 90 if sat_verdict == "low" else (65 if sat_verdict == "medium" else 40)
        
        adv_feasibility = adv_result.get("feasibility_score", 82)
        if isinstance(adv_feasibility, (int, float)):
            feasibility_score = int(adv_feasibility)
        else:
            feasibility_score = 80
            
        evidence_strength = min(100, 60 + len(evidence_list) * 8)
        survival_score = round(novelty_score * 0.40 + feasibility_score * 0.40 + evidence_strength * 0.20)
        
        survivors_data.append({
            "id": f"proj_{hash(cand['title']) & 0xffffff}",
            "title": cand["title"],
            "one_line_description": cand.get("one_line_description", cand.get("problem")),
            "problem": cand.get("problem"),
            "proposed_mechanism": cand.get("proposed_mechanism"),
            "saturation_verdict": sat_verdict,
            "feasibility_score": feasibility_score,
            "survival_score": survival_score,
            "evidence_mode": evidence_mode,
            "judgment": judgment,
            "evidence": evidence_dict,
            "gap_analysis": gap_usp,
            "adversarial_evaluation": adv_result
        })


    rejected_data = []
    for item in rejected_items:
        cand = item["candidate"]
        rejected_data.append({
            "title": cand["title"],
            "one_line_description": cand.get("one_line_description"),
            "problem": cand.get("problem"),
            "judgment": item["judgment"],
            "rejection_reason": item.get("rejection_reason")
        })

    return {
        "status": "success",
        "total_generated": len(candidates),
        "total_rejected": len(rejected_data),
        "survivors": survivors_data,
        "rejected": rejected_data
    }
