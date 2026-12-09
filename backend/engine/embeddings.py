import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def calculate_cosine_similarity(text1: str, text2: str) -> float:
    """
    Computes cosine similarity between two text strings using TF-IDF vectorization.
    """
    if not text1 or not text2:
        return 0.0
    try:
        vectorizer = TfidfVectorizer(stop_words='english')
        tfidf = vectorizer.fit_transform([text1, text2])
        sim = cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0]
        return float(sim)
    except Exception:
        # Fallback keyword overlap
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        if not words1 or not words2:
            return 0.0
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        return len(intersection) / len(union)

def rank_results_by_embedding(candidate_text: str, retrieved_results: list[dict]) -> list[dict]:
    """
    Ranks retrieved results by cosine similarity to candidate problem + mechanism.
    Each result in retrieved_results should have 'title' and 'description' or 'snippet'.
    """
    scored = []
    for item in retrieved_results:
        target_text = f"{item.get('title', '')} {item.get('description', '')} {item.get('snippet', '')}"
        score = calculate_cosine_similarity(candidate_text, target_text)
        item_copy = dict(item)
        item_copy["embedding_score"] = round(score, 4)
        scored.append(item_copy)
    
    scored.sort(key=lambda x: x["embedding_score"], reverse=True)
    return scored
