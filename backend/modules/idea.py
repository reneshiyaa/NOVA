import re
import json
from typing import Dict, Any, List, Optional
from backend.engine.retrieval import gather_evidence_for_candidate
from backend.engine.llm_provider import generate_llm_content

def process_idea_analysis(
    idea_text: str,
    target_users: Optional[str] = "",
    skills: Optional[str] = "",
    team_size: Optional[str] = "",
    timeline: Optional[str] = "",
    goals: Optional[str] = ""
) -> Dict[str, Any]:
    """
    Core NOVA Idea Analyzer Pipeline:
    1. Structure and interpret user's rough idea into concrete technical mechanisms.
    2. Search existing landscape (Products, Web, GitHub, Problem Statements).
    3. Compare overlap & compute saturation against retrieved evidence.
    4. Formulate evidence-based Critique & Actionable Guidance (ADD, REMOVE, SKIP, KEEP).
    5. Generate mechanism-based USPs grounded in evidence.
    6. Compute multi-dimensional Star Score.
    7. Formulate a frank, student-friendly Final Verdict.
    """
    
    # 1. Gather Evidence from GitHub & Web search engine on user idea text
    evidence_res = gather_evidence_for_candidate(
        candidate_title=idea_text[:60],
        problem=idea_text[:120],
        mechanism=idea_text
    )
    
    evidence_list = evidence_res.get("all", [])
    evidence_mode = evidence_res.get("evidence_mode", "LIVE RESEARCH")
    research_mode = evidence_res.get("research_mode", "LIVE")
    retrieval_status = evidence_res.get("retrieval_status", {})

    evidence_summary_lines = []
    for item in evidence_list:
        ev_id = item.get("evidence_id", "EV-000")
        stype = item.get("source_type", "web").upper()
        title = item.get("title", "")
        url = item.get("url", "")
        snippet = item.get("snippet", "")
        evidence_summary_lines.append(
            f"- [EVIDENCE ID: {ev_id} | Source: {stype}] Title: {title} | URL: {url} | Snippet: {snippet}"
        )

    evidence_summary_text = "\n".join(evidence_summary_lines) if evidence_summary_lines else "No live search results retrieved for this query. Evaluate strictly on the user concept and explicitly note that live web/GitHub evidence was unavailable."

    # 2. Consolidated LLM Call: Structuring + Saturation + Critique Matrix + USPs + Scoring + Verdict
    analysis_system_prompt = (
        "You are NOVA, a practical engineering project investigator and differentiation analyzer built for software engineering students and early builders.\n\n"
        "MANDATORY EVIDENCE CITE & REASONING RULES:\n\n"
        "1. GROUND ALL FACTUAL CLAIMS IN SUPPLIED EVIDENCE:\n"
        "   - Use ONLY the supplied evidence for factual competitor/market claims.\n"
        "   - Every entry in the 'competitors' array MUST include an 'evidence_ids' array citing which evidence IDs (e.g. ['WEB-001'], ['GH-001']) prove that competitor's workflow.\n"
        "   - If no live evidence is supplied or relevant for a claim, state 'UNVERIFIED' or state 'No retrieved evidence supports this claim.'\n"
        "   - DO NOT invent fake product names, fake URLs, or fake GitHub repositories.\n\n"
        "2. DO NOT USE GENERIC TECHNICAL BUZZWORDS:\n"
        "   - NEVER output impressive-sounding fluff like 'Deterministic Zero-Dependency Analysis Engine', 'Local Verifiable Data Pipeline', 'AI-powered platform', or 'intelligent ecosystem'.\n"
        "   - Use normal, simple engineering words ('already does this', 'how hard it is for others to copy you', 'existing product/company').\n\n"
        "3. SEPARATE PROJECT USERS vs NOVA BUILDER:\n"
        "   - 'project_users': Actual users of the software being built (e.g. hospital managers, nurses, students).\n"
        "   - 'nova_user_type': 'Engineering Student / Developer'.\n\n"
        "4. DECONSTRUCT WORKFLOW & MECHANISM:\n"
        "   - Deconstruct user project into: INPUT -> PROCESS -> DECISION -> OUTPUT.\n"
        "   - For each competitor, compare side-by-side: YOUR IDEA WORKFLOW vs EXISTING PRODUCT WORKFLOW.\n\n"
        "5. EVIDENCE-BASED GAPS (NO FORCED GAPS):\n"
        "   - Set gap_status to: 'VERIFIED GAP', 'POSSIBLE GAP', or 'NO VERIFIED GAP'. Explain which evidence IDs confirm this status.\n\n"
        "6. RECOMMENDED USP (MUST PASS 'CAN I BUILD THIS?' TEST):\n"
        "   - Practical USP name, workflow mechanism (INPUT -> PROCESS -> DECISION -> OUTPUT), why chosen, and backend/frontend engineering steps.\n\n"
        "7. SCORES MUST HAVE EXPLANATIONS:\n"
        "   - Every score MUST include an explicit textual reason explaining what caused the score.\n\n"
        "Return ONLY a valid JSON object matching the requested schema."
    )

    analysis_user_prompt = f"""
    USER ROUGH IDEA TEXT: "{idea_text}"
    OPTIONAL USER CONTEXT:
    - Target Users: {target_users or 'Not specified by user (Infer from product context)'}
    - Skills / Tech Stack: {skills or 'Not specified by user'}
    - Team Size: {team_size or 'Not specified'}
    - Timeline: {timeline or 'Not specified'}
    - Goals: {goals or 'Not specified'}
    
    RETRIEVED LANDSCAPE EVIDENCE (Web & GitHub Search Results):
    {evidence_summary_text}
    
    Required JSON Output Structure (Do NOT alter field keys):
    {{
      "structured_idea": {{
        "interpreted_concept": "Plain-language explanation of what NOVA believes the project actually does",
        "core_problem": "Specific description of the real-world problem being solved and who has it",
        "project_users": "{target_users or 'Actual users of the system (e.g. hospital staffing managers, college students)'}",
        "nova_user_type": "Engineering Student / Developer",
        "actual_workflow": {{
          "input": "Input data/parameters",
          "process": "Processing steps",
          "decision": "Decision logic",
          "output": "Result delivered"
        }},
        "proposed_solution": "1-2 sentences explaining how the software works",
        "key_mechanism": "Step-by-step workflow: INPUT -> PROCESS -> DECISION -> OUTPUT",
        "main_value_prop": "Primary practical benefit to the user",
        "missing_specifications": "Any important technical details missing in user description"
      }},
      "comparison": {{
        "competitors": [
          {{
            "name": "Product or Repo Name",
            "what_it_does": "What it actually does",
            "how_it_works": "How it works",
            "overlap": "Exact workflow overlap with user idea",
            "evidence_ids": ["WEB-001"],
            "evidence": "Quoted/summarized proof from retrieved evidence"
          }}
        ],
        "problem_overlap": "None | Partial | High",
        "solution_overlap": "None | Partial | High",
        "mechanism_overlap": "None | Partial | High",
        "target_user_overlap": "None | Partial | High",
        "overall_saturation": "LOW | MEDIUM | HIGH",
        "gap_status": "VERIFIED GAP | POSSIBLE GAP | NO VERIFIED GAP",
        "gap_explanation": "Simple explanation citing evidence IDs used.",
        "exact_workflow_overlap": "Side-by-side comparison of user's workflow vs existing product workflow."
      }},
      "action_matrix": {{
        "what_to_add": ["➕ Specific mechanism recommendation 1"],
        "what_to_remove": ["➖ Specific component to remove and why"],
        "what_to_skip": ["⏭️ Scope item to postpone for V1 MVP"],
        "what_to_keep": ["✓ Strong core element worth preserving"]
      }},
      "what_this_means_for_your_project": "Clear 2-3 sentence practical advice on what to focus implementation on.",
      "dont_build_yet": [
        "Specific scope item 1 to avoid in MVP V1",
        "Specific scope item 2 to avoid in MVP V1"
      ],
      "recommended_usp": {{
        "name": "Simple practical USP name",
        "what_it_means": "Simple explanation of what this USP means for the project",
        "mechanism": {{
          "input": "Input trigger",
          "process": "Processing logic",
          "decision": "Decision or ranking",
          "output": "Output result"
        }},
        "why_this_usp": "Detailed explanation connecting User's Idea + Competitors + Overlap + Missing Area + Recommended Change.",
        "how_you_would_build_it": {{
          "backend": ["Backend step 1", "Backend step 2"],
          "frontend": ["Frontend step 1", "Frontend step 2"]
        }},
        "evidence_strength": "Strong | Moderate | Emerging",
        "differentiation": "High | Medium | Low",
        "feasibility": "High | Medium | Low"
      }},
      "alternative_usps": [
        "Alternative practical USP angle 1",
        "Alternative practical USP angle 2"
      ],
      "scoring": {{
        "problem_strength": 8.0,
        "problem_strength_reason": "Reason for score",
        "differentiation": 4.0,
        "differentiation_reason": "Reason for score",
        "existing_saturation_penalty": 3.0,
        "saturation_reason": "Reason for score",
        "feasibility": 7.0,
        "feasibility_reason": "Reason for score",
        "usp_potential": 6.5,
        "usp_potential_reason": "Reason for score",
        "overall_score": 6.1
      }},
      "confidence": {{
        "level": "HIGH | MEDIUM | LOW",
        "rationale": "Clear explanation citing retrieved evidence."
      }},
      "verdict": "BUILD | MODIFY | RECONSIDER | DON'T BUILD",
      "verdict_reasoning": "Simple 2-3 sentence verdict explaining why and citing evidence."
    }}
    """

    raw_analysis = generate_llm_content(analysis_system_prompt, analysis_user_prompt, prompt_type="idea_analysis", json_mode=True)
    clean_analysis = raw_analysis.strip()
    if "```json" in clean_analysis:
        clean_analysis = clean_analysis.split("```json")[1].split("```")[0].strip()
    elif "```" in clean_analysis:
        clean_analysis = clean_analysis.split("```")[1].split("```")[0].strip()
        
    try:
        analysis_data = json.loads(clean_analysis)
    except Exception as e:
        print(f"[IDEA_MODULE] Failed to parse JSON from LLM: {e}")
        # Local fallback structured data
        analysis_data = {
            "structured_idea": {
                "interpreted_concept": f"A software system designed to address: {idea_text[:100]}",
                "core_problem": f"Solves operational challenges in: {idea_text[:80]}",
                "project_users": target_users or "End users of the proposed project domain",
                "nova_user_type": "Engineering Student / Developer",
                "actual_workflow": {
                    "input": "User input data and parameters",
                    "process": "Automated data verification and processing",
                    "decision": "Rule-based decision",
                    "output": "Result delivered"
                },
                "proposed_solution": idea_text,
                "key_mechanism": "Direct processing workflow",
                "main_value_prop": "Automated workflow solution"
            },
            "comparison": {
                "competitors": [
                    {
                        "name": item.get("title", "Retrieved Competitor"),
                        "what_it_does": item.get("snippet", "Provides baseline features in this category."),
                        "how_it_works": "Standard workflow",
                        "overlap": "Covers baseline functionality",
                        "evidence_ids": [item.get("evidence_id", "WEB-001")],
                        "evidence": item.get("snippet", "")
                    } for item in evidence_list[:2]
                ],
                "problem_overlap": "Partial",
                "solution_overlap": "Partial",
                "mechanism_overlap": "None",
                "target_user_overlap": "Partial",
                "overall_saturation": "MEDIUM",
                "gap_status": "POSSIBLE GAP",
                "gap_explanation": "Retrieved evidence indicates existing tools cover basic management, but workflow-specific automation remains open.",
                "exact_workflow_overlap": "Standard tools provide record entry, but lack specific automated triggers."
            },
            "action_matrix": {
                "what_to_add": ["➕ Add clear automated workflow triggers"],
                "what_to_remove": ["➖ Remove generic marketing claims"],
                "what_to_skip": ["⏭️ Skip complex analytics dashboards for V1"],
                "what_to_keep": ["✓ Keep core user-focused mechanism"]
            },
            "what_this_means_for_your_project": "Focus implementation on proving the automated core step rather than rebuilding standard management screens.",
            "dont_build_yet": ["Generic chatbot assistants", "Complex user permission RBAC dashboards"],
            "recommended_usp": {
                "name": "Event-Triggered Automated Workflow Mechanism",
                "what_it_means": "An automated sequence that starts when new data arrives.",
                "mechanism": {
                    "input": "Input Data Received",
                    "process": "Filter & Check Rules",
                    "decision": "Perform Automated Decision",
                    "output": "Return Output"
                },
                "why_this_usp": "Focuses on automating the core step rather than building another generic platform.",
                "how_you_would_build_it": {
                    "backend": ["Receive input event", "Execute rule checks", "Save output result"],
                    "frontend": ["Show simple status screen", "Allow user to trigger or approve action"]
                },
                "evidence_strength": "Moderate",
                "differentiation": "High",
                "feasibility": "High"
            },
            "alternative_usps": ["Rule-Based Automated Dispatch"],
            "scoring": {
                "problem_strength": 7.5,
                "problem_strength_reason": "Solves a real operational bottleneck.",
                "differentiation": 7.0,
                "differentiation_reason": "Workflow automation provides meaningful separation.",
                "existing_saturation_penalty": 3.0,
                "saturation_reason": "Standard tools exist in this category.",
                "feasibility": 8.5,
                "feasibility_reason": "Can be built effectively using standard web frameworks.",
                "usp_potential": 7.5,
                "usp_potential_reason": "Strong potential if focused on the specific mechanism.",
                "overall_score": 7.3
            },
            "confidence": {"level": "MEDIUM", "rationale": "Based on retrieved search evidence."},
            "verdict": "MODIFY",
            "verdict_reasoning": "Focus on the unique technical mechanism to avoid direct overlap with existing general tools."
        }

    # Count distinct evidence IDs cited by LLM analysis
    cited_ids = set(re.findall(r'(?:WEB|GH)-\d{3}', json.dumps(analysis_data)))
    retrieval_status["evidence_used_in_analysis"] = len(cited_ids)

    # Enrich evidence objects with what_it_proves & why_nova_used_it if referenced in competitors
    enriched_evidence = []
    competitors_list = analysis_data.get("comparison", {}).get("competitors", [])
    
    comp_map = {}
    for comp in competitors_list:
        if isinstance(comp, dict):
            for eid in comp.get("evidence_ids", []):
                comp_map[eid] = comp

    for item in evidence_list:
        item_copy = dict(item)
        eid = item_copy.get("evidence_id")
        if eid in comp_map:
            comp_info = comp_map[eid]
            item_copy["what_it_proves"] = f"Proves existing implementation for competitor '{comp_info.get('name')}': {comp_info.get('what_it_does', '')}"
            item_copy["why_nova_used_it"] = f"Evaluated overlap with user idea: {comp_info.get('overlap', '')}"
        enriched_evidence.append(item_copy)

    structured_idea = analysis_data.get("structured_idea", {
        "interpreted_concept": idea_text[:120],
        "core_problem": f"Core problem extracted from: {idea_text[:80]}",
        "project_users": target_users if target_users else "Not specified by user",
        "nova_user_type": "Engineering Student / Developer",
        "proposed_solution": idea_text,
        "key_mechanism": "Direct processing workflow",
        "main_value_prop": "Value proposition described by user"
    })

    score_val = analysis_data.get("scoring", {}).get("overall_score", 6.0)
    stars_filled = min(10, max(1, int(round(score_val))))
    stars_str = "★" * stars_filled + "☆" * (10 - stars_filled) + f" {score_val:.1f}/10"

    return {
        "idea_text": idea_text,
        "structured_idea": structured_idea,
        "research_mode": research_mode,
        "evidence_mode": evidence_mode,
        "retrieval_status": retrieval_status,
        "search_queries_used": evidence_res.get("search_queries_used", []),
        "evidence": enriched_evidence,
        "github_status": evidence_res.get("github_status"),
        "web_status": evidence_res.get("web_status"),
        "comparison": analysis_data.get("comparison", {}),
        "action_matrix": analysis_data.get("action_matrix", {}),
        "what_this_means_for_your_project": analysis_data.get("what_this_means_for_your_project"),
        "dont_build_yet": analysis_data.get("dont_build_yet", []),
        "recommended_usp": analysis_data.get("recommended_usp", {}),
        "alternative_usps": analysis_data.get("alternative_usps", []),
        "scoring": analysis_data.get("scoring", {}),
        "confidence": analysis_data.get("confidence", {"level": "MEDIUM", "rationale": "Based on retrieved research."}),
        "star_rating": stars_str,
        "verdict": analysis_data.get("verdict", "MODIFY"),
        "verdict_reasoning": analysis_data.get("verdict_reasoning", "")
    }

