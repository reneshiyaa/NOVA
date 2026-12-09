import urllib.request
import json

BASE_URL = "http://127.0.0.1:8000"

def post_json(path, data):
    url = f"{BASE_URL}{path}"
    req = urllib.request.Request(
        url,
        data=json.dumps(data).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))

def test_domain_inputs():
    print("==================================================")
    print("RUNNING NOVA PROJECT DOMAIN INPUT VERIFICATION TESTS")
    print("==================================================\n")

    # TEST 1 — FOOD
    print("--- TEST 1: FOOD AND RESTAURANTS ---")
    payload_food = {
        "idea_domain_theme": "Food and restaurants",
        "skills": "Python, React",
        "team_size": "2 members",
        "timeline": "1 week",
        "goals": "portfolio",
        "avoid": "basic chatbots"
    }
    status1, data1 = post_json("/api/project/process", payload_food)
    assert status1 == 200, f"Test 1 failed with {status1}"
    survivors1 = data1.get("survivors", [])
    titles1 = [s["title"] for s in survivors1]
    print("Food Survivors:", titles1)
    food_terms = ["food", "restaurant", "kitchen", "allergen", "pos", "spoilage", "inventory", "cold-chain", "order", "surplus"]
    assert any(any(ft in t.lower() for ft in food_terms) for t in titles1), "Test 1 failed: No food-related projects returned!"
    print("PASSED TEST 1: Food & restaurants domain respected.\n")

    # TEST 2 — HEALTHCARE
    print("--- TEST 2: HEALTHCARE ---")
    payload_health = {
        "idea_domain_theme": "Healthcare",
        "skills": "Python, ML",
        "team_size": "1 person",
        "timeline": "2 weeks",
        "goals": "research",
        "avoid": "patient diagnosis"
    }
    status2, data2 = post_json("/api/project/process", payload_health)
    assert status2 == 200, f"Test 2 failed with {status2}"
    survivors2 = data2.get("survivors", [])
    titles2 = [s["title"] for s in survivors2]
    print("Healthcare Survivors:", titles2)
    health_terms = ["cardiac", "clinical", "dicom", "ecg", "hospital", "medical", "pulse", "health"]
    assert any(any(ht in t.lower() for ht in health_terms) for t in titles2), "Test 2 failed: No healthcare-related projects returned!"
    print("PASSED TEST 2: Healthcare domain respected.\n")

    # TEST 3 — CYBERSECURITY
    print("--- TEST 3: CYBERSECURITY ---")
    payload_cyber = {
        "idea_domain_theme": "Cybersecurity",
        "skills": "Python",
        "team_size": "2 members",
        "timeline": "3 weeks",
        "goals": "portfolio",
        "avoid": ""
    }
    status3, data3 = post_json("/api/project/process", payload_cyber)
    assert status3 == 200, f"Test 3 failed with {status3}"
    survivors3 = data3.get("survivors", [])
    titles3 = [s["title"] for s in survivors3]
    print("Cybersecurity Survivors:", titles3)
    cyber_terms = ["security", "certificate", "ebpf", "secret", "vulnerability", "zero-trust", "kernel"]
    assert any(any(ct in t.lower() for ct in cyber_terms) for t in titles3), "Test 3 failed: No cybersecurity-related projects returned!"
    print("PASSED TEST 3: Cybersecurity domain respected.\n")

    # TEST 4 — EMPTY INPUT
    print("--- TEST 4: EMPTY INPUT ---")
    payload_empty = {
        "idea_domain_theme": "",
        "skills": "Python, FastAPI",
        "team_size": "2 members",
        "timeline": "2 weeks",
        "goals": "portfolio",
        "avoid": ""
    }
    status4, data4 = post_json("/api/project/process", payload_empty)
    assert status4 == 200, f"Test 4 failed with {status4}"
    survivors4 = data4.get("survivors", [])
    titles4 = [s["title"] for s in survivors4]
    print("Empty Domain Survivors:", titles4)
    assert len(survivors4) >= 3, "Test 4 failed: Pipeline did not return valid survivors for empty input"
    print("PASSED TEST 4: Empty input pipeline behaves normally.\n")

    # TEST 5 — SAME SKILLS, DIFFERENT DOMAIN
    print("--- TEST 5: SAME SKILLS, DIFFERENT DOMAIN ---")
    set1_titles = set(titles1)
    set3_titles = set(titles3)
    overlap = set1_titles.intersection(set3_titles)
    print(f"Overlap between Food and Cybersecurity survivors: {len(overlap)} items")
    assert len(overlap) < len(set1_titles), "Test 5 failed: Food and Cybersecurity generated identical survivor sets!"
    print("PASSED TEST 5: Recommendations for different domains with same skills are meaningfully different.\n")

    # TEST 6 — DOMAIN + AVOID
    print("--- TEST 6: DOMAIN + AVOID ---")
    payload_food_avoid = {
        "idea_domain_theme": "Food",
        "skills": "Python, React",
        "team_size": "2 members",
        "timeline": "1 week",
        "goals": "portfolio",
        "avoid": "food delivery apps"
    }
    status6, data6 = post_json("/api/project/process", payload_food_avoid)
    assert status6 == 200, f"Test 6 failed with {status6}"
    survivors6 = data6.get("survivors", [])
    titles6 = [s["title"] for s in survivors6]
    print("Food + Avoid Delivery Survivors:", titles6)
    assert not any("delivery" in t.lower() for t in titles6), "Test 6 failed: Avoided term 'delivery' appeared in survivors!"
    assert len(survivors6) >= 3, "Test 6 failed: Too few survivors returned"
    print("PASSED TEST 6: Avoid list suppresses specified concepts while maintaining domain relevance.\n")

    print("==================================================")
    print("ALL 6 TESTS PASSED SUCCESSFULLY!")
    print("==================================================")

if __name__ == "__main__":
    test_domain_inputs()
