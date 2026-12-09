import httpx
import json

BASE_URL = "http://127.0.0.1:8000"

def run_test_suite():
    client = httpx.Client(timeout=120.0)

    print("==================================================")
    print("NOVA INPUT DIVERSITY & CONDITIONING SUITE (TESTS 1-8)")
    print("==================================================")

    # TEST 1: Python, 1 person, 7 days, Research, avoid chatbots
    payload_1 = {
        "skills": "Python",
        "team_size": "1 person",
        "timeline": "7 days",
        "goals": "Research",
        "avoid": "chatbots"
    }
    r1 = client.post(f"{BASE_URL}/api/project/process", json=payload_1).json()
    survivors_1 = [s["title"] for s in r1.get("survivors", [])]
    print("\nTEST 1 (Python, 1 person, 7 days, Research, avoid chatbots):")
    for idx, t in enumerate(survivors_1, 1):
        print(f"  {idx}. {t}")

    # TEST 2: JavaScript/React, 4 people, 24 hours, Hackathon, avoid dashboards
    payload_2 = {
        "skills": "JavaScript, React",
        "team_size": "4 people",
        "timeline": "24 hours",
        "goals": "Hackathon",
        "avoid": "dashboards"
    }
    r2 = client.post(f"{BASE_URL}/api/project/process", json=payload_2).json()
    survivors_2 = [s["title"] for s in r2.get("survivors", [])]
    print("\nTEST 2 (JavaScript, React, 4 people, 24 hours, Hackathon, avoid dashboards):")
    for idx, t in enumerate(survivors_2, 1):
        print(f"  {idx}. {t}")

    # TEST 3: Cybersecurity, 2 people, 1 month, Startup, avoid healthcare
    payload_3 = {
        "skills": "Cybersecurity",
        "team_size": "2 people",
        "timeline": "1 month",
        "goals": "Startup",
        "avoid": "healthcare"
    }
    r3 = client.post(f"{BASE_URL}/api/project/process", json=payload_3).json()
    survivors_3 = [s["title"] for s in r3.get("survivors", [])]
    print("\nTEST 3 (Cybersecurity, 2 people, 1 month, Startup, avoid healthcare):")
    for idx, t in enumerate(survivors_3, 1):
        print(f"  {idx}. {t}")

    # TEST 4: Same input submitted twice (consistency check)
    r4 = client.post(f"{BASE_URL}/api/project/process", json=payload_1).json()
    survivors_4 = [s["title"] for s in r4.get("survivors", [])]
    print("\nTEST 4 (Repeat Test 1 payload for consistency):")
    for idx, t in enumerate(survivors_4, 1):
        print(f"  {idx}. {t}")

    # TEST 5: Change ONLY goal (Research -> Hackathon)
    payload_5 = dict(payload_1, goals="Hackathon")
    r5 = client.post(f"{BASE_URL}/api/project/process", json=payload_5).json()
    survivors_5 = [s["title"] for s in r5.get("survivors", [])]
    print("\nTEST 5 (Change ONLY Goal: Research -> Hackathon):")
    for idx, t in enumerate(survivors_5, 1):
        print(f"  {idx}. {t}")

    # TEST 6: Change ONLY skills (Python -> Cybersecurity)
    payload_6 = dict(payload_1, skills="Cybersecurity")
    r6 = client.post(f"{BASE_URL}/api/project/process", json=payload_6).json()
    survivors_6 = [s["title"] for s in r6.get("survivors", [])]
    print("\nTEST 6 (Change ONLY Skills: Python -> Cybersecurity):")
    for idx, t in enumerate(survivors_6, 1):
        print(f"  {idx}. {t}")

    # TEST 7: Change ONLY avoid list (avoid="attendance")
    payload_7 = dict(payload_1, avoid="attendance, facial")
    r7 = client.post(f"{BASE_URL}/api/project/process", json=payload_7).json()
    survivors_7 = [s["title"] for s in r7.get("survivors", [])]
    print("\nTEST 7 (Change ONLY Avoid: avoid='attendance, facial'):")
    for idx, t in enumerate(survivors_7, 1):
        print(f"  {idx}. {t}")

    # TEST 8: Change ONLY timeline (7 days -> 1 month)
    payload_8 = dict(payload_1, timeline="1 month")
    r8 = client.post(f"{BASE_URL}/api/project/process", json=payload_8).json()
    survivors_8 = [s["title"] for s in r8.get("survivors", [])]
    print("\nTEST 8 (Change ONLY Timeline: 7 days -> 1 month):")
    for idx, t in enumerate(survivors_8, 1):
        print(f"  {idx}. {t}")

    print("\n==================================================")
    print("DIVERSITY CHECK: Test 1 vs Test 2 vs Test 3 overlap check")
    print("==================================================")
    overlap_1_2 = set(survivors_1).intersection(set(survivors_2))
    overlap_1_3 = set(survivors_1).intersection(set(survivors_3))
    print(f"Overlap Test 1 & Test 2: {len(overlap_1_2)} items ({overlap_1_2})")
    print(f"Overlap Test 1 & Test 3: {len(overlap_1_3)} items ({overlap_1_3})")
    assert len(overlap_1_2) < 2, "Test 1 and Test 2 should produce distinct survivor sets!"
    assert len(overlap_1_3) < 2, "Test 1 and Test 3 should produce distinct survivor sets!"
    print("SUCCESS: Input conditioning and candidate diversity verified!")

if __name__ == "__main__":
    run_test_suite()
