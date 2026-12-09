import sys
import os

# Ensure backend can be imported
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from backend.modules.hack import process_hack_pipeline

def test_paste_challenge_student_protests():
    print("=== TEST 1: Paste Challenge - College students protest platform ===")
    result = process_hack_pipeline(
        mode="paste",
        problem_text="College students protest platform",
        domain="AI",
        constraints={}
    )
    cards = result.get("opportunity_cards", [])
    assert len(cards) > 0, "No opportunity cards returned!"
    
    print(f"Returned {len(cards)} opportunity cards:")
    unrelated_found = False
    for i, card in enumerate(cards, 1):
        title = card.get("title", "")
        desc = card.get("description", "")
        summary = card.get("opportunity_summary", "")
        print(f"  Card {i}: {title}")
        print(f"    Summary: {summary[:100]}...")
        
        if "Automated Software Engineering Exception Detection" in title:
            unrelated_found = True
            
        # Check relevance to student protest / campus organizing
        text = f"{title} {desc} {summary}".lower()
        has_relevance = any(kw in text for kw in [
            "student", "protest", "campus", "activis", "organiz", "civil", "rights", "advocacy", "safety", "verification", "rally", "assembly"
        ])
        assert has_relevance, f"Card '{title}' does not seem relevant to student protest input! Text: {text}"
        
    assert not unrelated_found, "Found hardcoded software engineering default concept!"
    print("TEST 1 PASSED!\n")
    return cards

def test_open_domain_food_donation():
    print("=== TEST 2: Open Domain - Food donation ===")
    result = process_hack_pipeline(
        mode="open",
        problem_text="",
        domain="Food donation",
        constraints={}
    )
    cards = result.get("opportunity_cards", [])
    assert len(cards) > 0, "No opportunity cards returned!"
    
    print(f"Returned {len(cards)} opportunity cards:")
    for i, card in enumerate(cards, 1):
        title = card.get("title", "")
        summary = card.get("opportunity_summary", "")
        print(f"  Card {i}: {title}")
        
        text = f"{title} {summary} {card.get('description', '')}".lower()
        has_relevance = any(kw in text for kw in [
            "food", "donat", "ngo", "surplus", "perishable", "meal", "waste", "redistribut", "pantry", "cold-chain", "hunger"
        ])
        assert has_relevance, f"Card '{title}' does not seem relevant to Food donation input! Text: {text}"
        
    print("TEST 2 PASSED!\n")
    return cards

def test_open_domain_healthcare():
    print("=== TEST 3: Open Domain - Healthcare ===")
    result = process_hack_pipeline(
        mode="open",
        problem_text="",
        domain="Healthcare",
        constraints={}
    )
    cards = result.get("opportunity_cards", [])
    assert len(cards) > 0, "No opportunity cards returned!"
    
    print(f"Returned {len(cards)} opportunity cards:")
    for i, card in enumerate(cards, 1):
        title = card.get("title", "")
        summary = card.get("opportunity_summary", "")
        print(f"  Card {i}: {title}")
        
        text = f"{title} {summary} {card.get('description', '')}".lower()
        has_relevance = any(kw in text for kw in [
            "health", "medic", "patient", "clinical", "triage", "telemetry", "hospital", "pharma", "care", "diagnosis", "well", "mental"
        ])
        assert has_relevance, f"Card '{title}' does not seem relevant to Healthcare input! Text: {text}"
        
    print("TEST 3 PASSED!\n")
    return cards

def test_open_domain_climate():
    print("=== TEST 4: Open Domain - Climate ===")
    result = process_hack_pipeline(
        mode="open",
        problem_text="",
        domain="Climate",
        constraints={}
    )
    cards = result.get("opportunity_cards", [])
    assert len(cards) > 0, "No opportunity cards returned!"
    
    print(f"Returned {len(cards)} opportunity cards:")
    for i, card in enumerate(cards, 1):
        title = card.get("title", "")
        summary = card.get("opportunity_summary", "")
        print(f"  Card {i}: {title}")
        
        text = f"{title} {summary} {card.get('description', '')}".lower()
        has_relevance = any(kw in text for kw in [
            "climat", "carbon", "emiss", "renewabl", "solar", "grid", "ecolog", "green", "sustainab", "environment"
        ])
        assert has_relevance, f"Card '{title}' does not seem relevant to Climate input! Text: {text}"
        
    print("TEST 4 PASSED!\n")
    return cards

def test_distinct_outputs(cards_protest, cards_food, cards_health):
    print("=== TEST 5: Verify Different Inputs Yield Non-Identical Card Sets ===")
    titles_protest = set(c["title"] for c in cards_protest)
    titles_food = set(c["title"] for c in cards_food)
    titles_health = set(c["title"] for c in cards_health)
    
    overlap_protest_food = titles_protest.intersection(titles_food)
    overlap_food_health = titles_food.intersection(titles_health)
    
    print(f"Protest vs Food overlap: {overlap_protest_food}")
    print(f"Food vs Health overlap: {overlap_food_health}")
    
    assert len(overlap_protest_food) == 0, "Protest and Food donation returned overlapping titles!"
    assert len(overlap_food_health) == 0, "Food donation and Healthcare returned overlapping titles!"
    print("TEST 5 PASSED!\n")

if __name__ == "__main__":
    cards_protest = test_paste_challenge_student_protests()
    cards_food = test_open_domain_food_donation()
    cards_health = test_open_domain_healthcare()
    cards_climate = test_open_domain_climate()
    test_distinct_outputs(cards_protest, cards_food, cards_health)
    print("ALL HACKATHON CONDITIONING TESTS PASSED SUCCESSFULLY!")
