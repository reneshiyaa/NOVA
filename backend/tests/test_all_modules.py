import httpx
import json

BASE_URL = "http://127.0.0.1:8000"

def test_everything():
    client = httpx.Client(timeout=120.0)

    # 1. Test Root
    r = client.get(f"{BASE_URL}/")
    print("1. Root Endpoint:", r.status_code, r.json())
    assert r.status_code == 200

    # 2. Test Section 2.7 Calibration Suite
    print("\n2. Running Section 2.7 Core Engine Calibration Suite...")
    r = client.get(f"{BASE_URL}/api/calibration/run")
    calib = r.json()
    print(f"Calibration Status: {calib.get('status')} ({calib.get('accuracy_percentage')}%)")
    assert r.status_code == 200
    assert calib.get("accuracy_percentage") >= 80.0

    # 3. Test NOVA Project Module
    print("\n3. Testing NOVA Project Module...")
    project_payload = {
        "skills": "Python, React, FastAPI",
        "team_size": "2 members",
        "timeline": "2 weeks",
        "goals": "portfolio",
        "avoid": "generic attendance apps"
    }
    r = client.post(f"{BASE_URL}/api/project/process", json=project_payload)
    proj_data = r.json()
    print(f"Project Output: Generated {proj_data.get('total_generated')}, Survivors: {len(proj_data.get('survivors'))}, Rejected: {len(proj_data.get('rejected'))}")
    assert r.status_code == 200
    assert len(proj_data.get("survivors")) >= 3

    # 4. Test Section 2.6 Adversarial Challenge Pass
    print("\n4. Testing Section 2.6 Adversarial Challenge Pass...")
    survivor = proj_data["survivors"][0]
    challenge_payload = {
        "candidate": survivor,
        "gap_analysis": survivor.get("gap_analysis", {}),
        "evidence": survivor.get("evidence", [])
    }
    r = client.post(f"{BASE_URL}/api/adversarial/challenge", json=challenge_payload)
    chal_data = r.json()
    print("Adversarial Verdict:", chal_data.get("verdict"), "| Feasibility:", chal_data.get("feasibility_score"))
    assert r.status_code == 200

    # 5. Test NOVA Hack Module
    print("\n5. Testing NOVA Hack Module...")
    hack_payload = {
        "mode": "paste",
        "problem_text": "Disaster Relief Response Optimization: Build an intelligent dispatch system for emergency rescue",
        "domain": "AI",
        "constraints": {"time_available": "24 hours", "team_size": "3 members"}
    }
    r = client.post(f"{BASE_URL}/api/hack/process", json=hack_payload)
    hack_data = r.json()
    print(f"Hack Output: Core Ask: {hack_data['extraction']['core_ask'][:50]}... | Cards: {len(hack_data.get('opportunity_cards'))}")
    assert r.status_code == 200
    assert len(hack_data.get("opportunity_cards")) > 0

    # 6. Test NOVA Pitch Module (Exact 8 Slides)
    print("\n6. Testing NOVA Pitch Module (Exact 8 Slides requested)...")
    pitch_payload = {
        "competition": "Global AI Challenge",
        "domain": "Artificial Intelligence",
        "team_size": "3 members",
        "slide_count": 8,
        "focus": "technical",
        "project_name": "NOVA zk-AST Engine"
    }
    r = client.post(f"{BASE_URL}/api/pitch/process", json=pitch_payload)
    pitch_data = r.json()
    print(f"Pitch Output: Requested: {pitch_data.get('requested_slide_count')}, Generated: {pitch_data.get('actual_generated_slide_count')} Slides")
    assert r.status_code == 200
    assert pitch_data.get("actual_generated_slide_count") == 8

    # 7. Test NOVA Pitch PPTX Export
    print("\n7. Testing NOVA Pitch PPTX Export...")
    export_payload = {
        "project_name": "NOVA_zk_AST",
        "slides": pitch_data.get("slides")
    }
    r = client.post(f"{BASE_URL}/api/pitch/export-pptx", json=export_payload)
    print(f"PPTX Export Response: {r.status_code}, Bytes: {len(r.content)}")
    assert r.status_code == 200
    assert len(r.content) > 1000

    # 8. Test NOVA Resume Module
    print("\n8. Testing NOVA Resume Differentiation Audit...")
    resume_payload = {
        "resume_text": "Software engineer who worked on an innovative project using AI. Led team communication and improved performance.",
        "target_role": "Full-Stack AI Engineer"
    }
    r = client.post(f"{BASE_URL}/api/resume/audit", json=resume_payload)
    res_data = r.json()
    print(f"Resume Audit Output: Distinctiveness Score: {res_data['audit'].get('distinctiveness_score')} | Flagged Phrases: {len(res_data['audit'].get('flagged_phrases'))}")
    assert r.status_code == 200

    print("\n==========================================")
    print("ALL MODULES END-TO-END VERIFICATION PASSED!")
    print("==========================================")

if __name__ == "__main__":
    test_everything()
