from typing import List, Dict, Any

def filter_candidates(scored_candidates: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Filters candidates according to Section 2.4:
    Rejects candidates where saturation_verdict == 'high' AND mechanism_overlap == 'high'.
    Preserves all stated reasons for rejection.
    Returns dictionary with 'survivors' (aiming for 3-5) and 'rejected'.
    """
    survivors = []
    rejected = []
    
    for item in scored_candidates:
        cand = item["candidate"]
        judgment = item["judgment"]
        evidence = item["evidence"]
        
        sat_verdict = str(judgment.get("saturation_verdict", "low")).lower()
        mech_overlap = str(judgment.get("mechanism_overlap", "none")).lower()
        reasoning = judgment.get("reasoning", "High saturation and existing implementation overlap.")
        
        if sat_verdict == "high" and mech_overlap == "high":
            rejected.append({
                "candidate": cand,
                "judgment": judgment,
                "evidence": evidence,
                "rejection_reason": f"Rejected (High Saturation & High Mechanism Overlap): {reasoning}"
            })
        else:
            survivors.append({
                "candidate": cand,
                "judgment": judgment,
                "evidence": evidence
            })
            
    return {
        "survivors": survivors,
        "rejected": rejected
    }
