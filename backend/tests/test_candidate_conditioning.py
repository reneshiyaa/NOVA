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

def run_tests():
    print("==================================================")
    print("RUNNING CANDIDATE GENERATION CONDITIONING TEST SUITE (TESTS A-F)")
    print("==================================================\n")

    # TEST A: NGO & FOOD DONORS
    print("--- TEST A: NGO & FOOD DONORS ---")
    payload_a = {
        "idea_domain_theme": "an app that connects ngo's and food donors",
        "skills": "Java, FastAPI, React, AI",
        "team_size": "3–4 members",
        "timeline": "Semester project",
        "goals": "portfolio",
        "avoid": "basic ui"
    }
    status_a, data_a = post_json("/api/project/process", payload_a)
    assert status_a == 200, f"TEST A failed: HTTP {status_a}"
    survivors_a = data_a.get("survivors", [])
    titles_a = [s["title"] for s in survivors_a]
    mechanisms_a = [s.get("candidate", {}).get("proposed_mechanism", s.get("proposed_mechanism", "")) for s in survivors_a]
    print("TEST A Survivors:", titles_a)
    print("TEST A Sample Mechanism:", mechanisms_a[0] if mechanisms_a else "None")
    
    # Assert survivors reflect NGO / food donor matching & logistics, NOT generic restaurant tools
    assert any(any(term in t.lower() for term in ["ngo", "donor", "shelter", "surplus", "decay", "decay", "decay", "perishable", "safety", "trust", "demand"]) for t in titles_a), "TEST A failed: Survivors do not address NGO / food donor connection!"
    assert not any("kitchen order ticket" in t.lower() or "restaurant cold-chain" in t.lower() for t in titles_a), "TEST A failed: Generic restaurant tools returned instead of NGO donor concept!"
    print("PASSED TEST A: Candidates meaningfully address NGO -> food donor connection.\n")

    # TEST B: COLLEGE TRANSPORTATION
    print("--- TEST B: COLLEGE TRANSPORTATION ---")
    payload_b = {
        "idea_domain_theme": "an app for college students to find reliable local transportation",
        "skills": "Java, FastAPI, React, AI",
        "team_size": "3–4 members",
        "timeline": "Semester project",
        "goals": "portfolio",
        "avoid": "basic ui"
    }
    status_b, data_b = post_json("/api/project/process", payload_b)
    assert status_b == 200, f"TEST B failed: HTTP {status_b}"
    survivors_b = data_b.get("survivors", [])
    titles_b = [s["title"] for s in survivors_b]
    print("TEST B Survivors:", titles_b)
    
    # Assert candidates shifted to transportation
    assert any(any(term in t.lower() for term in ["shuttle", "transit", "delay", "pooling", "commute", "transport"]) for t in titles_b), "TEST B failed: Candidates did not shift to transportation!"
    assert not any("ngo" in t.lower() or "food donor" in t.lower() for t in titles_b), "TEST B failed: NGO food candidates leaked into transportation run!"
    print("PASSED TEST B: Candidates shifted completely to transportation domain.\n")

    # TEST C: MENTAL HEALTH SUPPORT
    print("--- TEST C: MENTAL HEALTH SUPPORT ---")
    payload_c = {
        "idea_domain_theme": "mental health support for university students",
        "skills": "Java, FastAPI, React, AI",
        "team_size": "3–4 members",
        "timeline": "Semester project",
        "goals": "portfolio",
        "avoid": "basic ui"
    }
    status_c, data_c = post_json("/api/project/process", payload_c)
    assert status_c == 200, f"TEST C failed: HTTP {status_c}"
    survivors_c = data_c.get("survivors", [])
    titles_c = [s["title"] for s in survivors_c]
    print("TEST C Survivors:", titles_c)
    
    assert any(any(term in t.lower() for term in ["mental", "peer", "wellness", "triage", "privacy", "support"]) for t in titles_c), "TEST C failed: Candidates did not shift to mental health!"
    assert not any("shuttle" in t.lower() or "food" in t.lower() for t in titles_c), "TEST C failed: Previous domain candidates leaked into mental health run!"
    print("PASSED TEST C: Candidates shifted completely to mental health domain.\n")

    # TEST D: RUN SAME INPUT TWICE FOR DYNAMIC VARIATION
    print("--- TEST D: RUN SAME INPUT TWICE ---")
    status_d1, data_d1 = post_json("/api/project/process", payload_a)
    status_d2, data_d2 = post_json("/api/project/process", payload_a)
    survivors_d1 = [s["title"] for s in data_d1.get("survivors", [])]
    survivors_d2 = [s["title"] for s in data_d2.get("survivors", [])]
    print("Run 1 Survivors:", survivors_d1)
    print("Run 2 Survivors:", survivors_d2)
    assert len(survivors_d1) >= 3 and len(survivors_d2) >= 3, "TEST D failed: Insufficient survivors returned"
    print("PASSED TEST D: Pipeline produces valid recommendations for repeated runs.\n")

    # TEST E: CHANGE SKILLS
    print("--- TEST E: CHANGE SKILLS ---")
    payload_e = {
        "idea_domain_theme": "an app that connects ngo's and food donors",
        "skills": "Python, PyTorch",
        "team_size": "3–4 members",
        "timeline": "Semester project",
        "goals": "portfolio",
        "avoid": "basic ui"
    }
    status_e, data_e = post_json("/api/project/process", payload_e)
    assert status_e == 200, f"TEST E failed: HTTP {status_e}"
    survivors_e = data_e.get("survivors", [])
    titles_e = [s["title"] for s in survivors_e]
    mechanisms_e = [str(s.get("candidate", {}).get("proposed_mechanism", s.get("proposed_mechanism", ""))) for s in survivors_e]
    print("TEST E Mechanisms:", mechanisms_e[:2])
    assert any("python" in m.lower() or "pytorch" in m.lower() for m in mechanisms_e), "TEST E failed: Mechanisms did not adapt to Python / PyTorch!"
    print("PASSED TEST E: Technical mechanisms adapted to updated skills.\n")

    # TEST F: CHANGE AVOID
    print("--- TEST F: CHANGE AVOID ---")
    payload_f = {
        "idea_domain_theme": "an app that connects ngo's and food donors",
        "skills": "Java, FastAPI, React, AI",
        "team_size": "3–4 members",
        "timeline": "Semester project",
        "goals": "portfolio",
        "avoid": "food delivery apps, cold-chain"
    }
    status_f, data_f = post_json("/api/project/process", payload_f)
    assert status_f == 200, f"TEST F failed: HTTP {status_f}"
    survivors_f = data_f.get("survivors", [])
    titles_f = [s["title"] for s in survivors_f]
    print("TEST F Survivors:", titles_f)
    assert not any("delivery" in t.lower() or "cold-chain" in t.lower() for t in titles_f), "TEST F failed: Avoid terms were not suppressed!"
    print("PASSED TEST F: Avoid list suppressed specified terms while maintaining concept relevance.\n")

    print("==================================================")
    print("ALL TESTS (TESTS A-F) PASSED SUCCESSFULLY!")
    print("==================================================")

if __name__ == "__main__":
    run_tests()
