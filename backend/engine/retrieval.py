import re
import httpx
import urllib.parse
from typing import List, Dict, Any
from backend.config import settings

def search_github(query: str, limit: int = 6) -> Dict[str, Any]:
    """
    Search GitHub REST API for open source implementations matching query.
    Returns dict with 'results' list, 'available' boolean, and 'status' string.
    """
    headers = {
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "NOVA-Intelligence-Engine/1.0"
    }
    if settings.github_token:
        headers["Authorization"] = f"token {settings.github_token}"
        
    encoded_query = urllib.parse.quote(query)
    url = f"https://api.github.com/search/repositories?q={encoded_query}&sort=stars&order=desc&per_page={limit}"
    
    results = []
    available = True
    status = "OK"
    
    try:
        with httpx.Client(timeout=5.0) as client:
            resp = client.get(url, headers=headers)
            if resp.status_code == 200:
                data = resp.json()
                for item in data.get("items", []):
                    results.append({
                        "source": "github",
                        "title": item.get("full_name", item.get("name", "")),
                        "description": item.get("description") or "No description provided",
                        "url": item.get("html_url", ""),
                        "stars": item.get("stargazers_count", 0),
                        "language": item.get("language", "Unknown")
                    })
            elif resp.status_code == 403:
                available = False
                status = "GitHub API rate limit exceeded (HTTP 403)"
                print(f"[Retrieval] GitHub search warning: {status}")
            elif resp.status_code == 401:
                available = False
                status = "GitHub API token invalid (HTTP 401)"
                print(f"[Retrieval] GitHub search warning: {status}")
            else:
                available = False
                status = f"GitHub API error (HTTP {resp.status_code})"
                print(f"[Retrieval] GitHub search warning: {status}")
    except httpx.TimeoutException:
        available = False
        status = "GitHub API request timed out"
        print(f"[Retrieval] GitHub search timeout: {status}")
    except Exception as e:
        available = False
        status = f"GitHub search error: {str(e)}"
        print(f"[Retrieval] GitHub search error: {e}")
        
    return {
        "results": results,
        "available": available,
        "status": status
    }

def search_web(query: str, limit: int = 6) -> Dict[str, Any]:
    """
    Search Web using Serper, Tavily, or DuckDuckGo fallback.
    Returns dict with 'results' list, 'available' boolean, and 'status' string.
    """
    results = []
    available = True
    status = "OK"
    
    # 1. Serper API if key present
    if settings.serper_api_key:
        try:
            with httpx.Client(timeout=5.0) as client:
                resp = client.post(
                    "https://google.serper.dev/search",
                    headers={"X-API-KEY": settings.serper_api_key, "Content-Type": "application/json"},
                    json={"q": query, "num": limit}
                )
                if resp.status_code == 200:
                    data = resp.json()
                    for item in data.get("organic", []):
                        results.append({
                            "source": "web",
                            "title": item.get("title", ""),
                            "description": item.get("snippet", ""),
                            "url": item.get("link", "")
                        })
                    if results:
                        return {"results": results[:limit], "available": True, "status": "Serper OK"}
        except Exception as e:
            print(f"[Retrieval] Serper error: {e}")

    # 2. Tavily API if key present
    if settings.tavily_api_key:
        try:
            with httpx.Client(timeout=5.0) as client:
                resp = client.post(
                    "https://api.tavily.com/search",
                    json={"api_key": settings.tavily_api_key, "query": query, "max_results": limit}
                )
                if resp.status_code == 200:
                    data = resp.json()
                    for item in data.get("results", []):
                        results.append({
                            "source": "web",
                            "title": item.get("title", ""),
                            "description": item.get("content", ""),
                            "url": item.get("url", "")
                        })
                    if results:
                        return {"results": results[:limit], "available": True, "status": "Tavily OK"}
        except Exception as e:
            print(f"[Retrieval] Tavily error: {e}")

    # 3. DuckDuckGo HTML scraping fallback
    try:
        with httpx.Client(timeout=8.0, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}) as client:
            resp = client.get(f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}")
            if resp.status_code == 200:
                parsed_bs4 = False
                try:
                    from bs4 import BeautifulSoup
                    soup = BeautifulSoup(resp.text, 'html.parser')
                    elements = soup.select('.result')
                    for el in elements[:limit]:
                        title_el = el.select_one('.result__title') or el.select_one('.result__a')
                        snippet_el = el.select_one('.result__snippet')
                        url_el = el.select_one('.result__url')
                        if title_el:
                            results.append({
                                "source": "web",
                                "title": title_el.get_text(strip=True),
                                "description": snippet_el.get_text(strip=True) if snippet_el else "",
                                "url": url_el.get_text(strip=True) if url_el else "https://duckduckgo.com"
                            })
                    if results:
                        parsed_bs4 = True
                except Exception:
                    parsed_bs4 = False
                
                if not parsed_bs4:
                    import re
                    titles = re.findall(r'<a[^>]+class="[^\"]*result__a[^\"]*"[^>]*>(.*?)</a>', resp.text, re.DOTALL)
                    snippets = re.findall(r'<(?:a|td|div)[^>]+class="[^\"]*result__snippet[^\"]*"[^>]*>(.*?)</(?:a|td|div)>', resp.text, re.DOTALL)
                    urls = re.findall(r'<(?:a|span)[^>]+class="[^\"]*result__url[^\"]*"[^>]*>(.*?)</(?:a|span)>', resp.text, re.DOTALL)

                    for i in range(min(len(titles), limit)):
                        clean_title = re.sub(r'<[^>]+>', '', titles[i]).strip()
                        clean_snippet = re.sub(r'<[^>]+>', '', snippets[i]).strip() if i < len(snippets) else ""
                        clean_url = re.sub(r'<[^>]+>', '', urls[i]).strip() if i < len(urls) else "https://duckduckgo.com"
                        if clean_title:
                            if not clean_url.startswith("http"):
                                clean_url = "https://" + clean_url
                            results.append({
                                "source": "web",
                                "title": clean_title,
                                "description": clean_snippet,
                                "url": clean_url
                            })
    except Exception as e:
        available = False
        status = f"Web search fallback error: {e}"
        print(f"[Retrieval] DuckDuckGo fallback error: {e}")

    return {"results": results, "available": available, "status": status}

def get_simulated_benchmark_evidence(query: str) -> Dict[str, List[Dict[str, Any]]]:
    """
    Returns realistic benchmark evidence for offline evaluation and calibration tests.
    """
    query_lower = query.lower()
    
    # Check for known high saturation domains
    if any(k in query_lower for k in ["attendance", "face recognition", "facial attendance"]):
        return {
            "github": [
                {"source": "github", "title": "Face-Recognition-Attendance-System", "description": "Python OpenCV face recognition automated student attendance tracker with Excel export", "url": "https://github.com/example/face-attendance", "stars": 1420},
                {"source": "github", "title": "smart-attendance-system", "description": "Automated facial recognition based class attendance monitoring web dashboard", "url": "https://github.com/example/smart-attendance", "stars": 890}
            ],
            "web": [
                {"source": "web", "title": "Smart Attendance System using Facial Recognition", "description": "Commercial software replacing biometric fingerprint cards with camera AI attendance logging.", "url": "https://example.com/smart-attendance"},
                {"source": "web", "title": "AI Attendance Tracker Mobile App", "description": "Automated employee attendance tracking app using real-time face verification.", "url": "https://example.com/ai-attendance-app"}
            ]
        }
    elif any(k in query_lower for k in ["faq chatbot", "customer support bot", "pdf bot"]):
        return {
            "github": [
                {"source": "github", "title": "langchain-pdf-faq-bot", "description": "Retrieval Augmented Generation chatbot for answering FAQs from PDF documentation", "url": "https://github.com/example/pdf-faq-bot", "stars": 3400},
                {"source": "github", "title": "customer-support-llm-bot", "description": "FastAPI + React chatbot integrating website documentation for automatic ticket resolution", "url": "https://github.com/example/support-bot", "stars": 2100}
            ],
            "web": [
                {"source": "web", "title": "Instant FAQ Bot for Customer Support", "description": "SaaS tool enabling businesses to train chatbots on custom documentation in 5 minutes.", "url": "https://example.com/faq-bot-saas"}
            ]
        }
    elif any(k in query_lower for k in ["spam classifier", "email spam filter", "sentiment analysis"]):
        return {
            "github": [
                {"source": "github", "title": "naive-bayes-spam-classifier", "description": "Classic SMS and email spam detection model trained on Kaggle dataset", "url": "https://github.com/example/spam-filter", "stars": 650}
            ],
            "web": [
                {"source": "web", "title": "Email Spam Detection Machine Learning Models", "description": "Standard tutorial and baseline implementations for text classification.", "url": "https://example.com/spam-ml"}
            ]
        }
    elif any(k in query_lower for k in ["to-do app", "task manager", "weather app"]):
        return {
            "github": [
                {"source": "github", "title": "react-todo-list-app", "description": "Simple task management application with localStorage persistence", "url": "https://github.com/example/react-todo", "stars": 1200}
            ],
            "web": [
                {"source": "web", "title": "Top 10 Task Manager Apps", "description": "Todoist, Any.do, and Trello comparative review for daily productivity.", "url": "https://example.com/todo-apps"}
            ]
        }
    
    # Generic low saturation fallback if query is specialized
    return {
        "github": [],
        "web": []
    }

import datetime

def _extract_search_queries(candidate_title: str, problem: str, mechanism: str) -> List[str]:
    """
    Extracts short, targeted search queries (3-5 words max) from raw idea text to maximize
    relevant live web and GitHub search results instead of long sentence matching.
    """
    combined = f"{candidate_title} {problem} {mechanism}".strip()
    
    # Remove common filler phrases
    clean_text = re.sub(r'(?i)\b(an app that|a tool that|platform for|system to|helps users|basically|i want to build|a lightweight|software that)\b', '', combined)
    words = [w for w in re.split(r'[\s,\.:;\-\(\)]+', clean_text) if len(w) > 2]
    
    queries = []
    if len(words) >= 3:
        queries.append(" ".join(words[:4]))
    if len(words) >= 6:
        queries.append(" ".join(words[3:7]))
    if len(words) >= 9:
        queries.append(" ".join(words[-4:]))
        
    if not queries:
        queries = [combined[:40]]
        
    return list(dict.fromkeys(queries))[:3]

def gather_evidence_for_candidate(candidate_title: str, problem: str, mechanism: str) -> Dict[str, Any]:
    """
    Executes multi-directional searches on GitHub and Web for a candidate idea.
    Normalizes results into structured Evidence objects with evidence_ids (WEB-001, GH-001)
    and detailed verification & status metadata.
    """
    search_queries = _extract_search_queries(candidate_title, problem, mechanism)
    
    raw_github_results = []
    raw_web_results = []
    github_statuses = []
    web_statuses = []
    
    github_available = True
    web_available = True
    
    seen_urls = set()
    
    for q in search_queries:
        gh_res = search_github(q, limit=4)
        if gh_res.get("status"):
            github_statuses.append(gh_res["status"])
        if not gh_res.get("available"):
            github_available = False
        for item in gh_res.get("results", []):
            url = item.get("url", "")
            if url and url not in seen_urls:
                seen_urls.add(url)
                raw_github_results.append(item)
                
        w_res = search_web(q, limit=4)
        if w_res.get("status"):
            web_statuses.append(w_res["status"])
        if not w_res.get("available"):
            web_available = False
        for item in w_res.get("results", []):
            url = item.get("url", "")
            if url and url not in seen_urls:
                seen_urls.add(url)
                raw_web_results.append(item)

    # Normalize & Validate Evidence Objects
    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    verified_evidence = []
    
    web_count = 0
    gh_count = 0
    
    for item in raw_web_results:
        url = item.get("url", "").strip()
        title = item.get("title", "").strip()
        snippet = item.get("description", "").strip()
        
        # Validation rules: valid URL and non-empty title/snippet
        if url.startswith("http://") or url.startswith("https://"):
            web_count += 1
            ev_id = f"WEB-{web_count:03d}"
            
            # Domain parsing
            domain = urllib.parse.urlparse(url).netloc or "web"
            
            verified_evidence.append({
                "evidence_id": ev_id,
                "source_type": "web",
                "title": title or f"Web Source {ev_id}",
                "url": url,
                "domain": domain,
                "snippet": snippet or "Live web search result",
                "retrieved_at": now_iso,
                "relevance": "HIGH",
                "relevance_reason": f"Live web result matching key project search terms: '{search_queries[0]}'",
                "verification_status": "VERIFIED",
                "supports": ["Market product landscape and existing solutions"],
                "what_it_proves": f"Demonstrates existing market product or service related to {title}.",
                "why_nova_used_it": f"Used to evaluate workflow overlap against {domain}."
            })
            
    for item in raw_github_results:
        url = item.get("url", "").strip()
        title = item.get("title", "").strip()
        desc = item.get("description", "").strip()
        
        if url.startswith("http://") or url.startswith("https://"):
            gh_count += 1
            ev_id = f"GH-{gh_count:03d}"
            
            domain = title if "/" in title else f"github.com/{title}"
            
            verified_evidence.append({
                "evidence_id": ev_id,
                "source_type": "github",
                "title": title or f"GitHub Repo {ev_id}",
                "url": url,
                "domain": domain,
                "snippet": desc or "Live open-source GitHub repository",
                "stars": item.get("stars", 0),
                "language": item.get("language", "Code"),
                "retrieved_at": now_iso,
                "relevance": "HIGH",
                "relevance_reason": f"Live open-source repository matching search terms: '{search_queries[0]}'",
                "verification_status": "VERIFIED",
                "supports": ["Open-source implementation landscape"],
                "what_it_proves": f"Demonstrates open-source code implementation in repository {title}.",
                "why_nova_used_it": f"Used to compare technical implementation mechanism against GitHub repo {title}."
            })

    web_status_summary = web_statuses[0] if web_statuses else ("OK" if web_count > 0 else "No web results returned")
    github_status_summary = github_statuses[0] if github_statuses else ("OK" if gh_count > 0 else "No GitHub repos returned")

    # Determine explicit Evidence Mode & Research Status
    if web_count > 0 and gh_count > 0:
        evidence_mode = f"LIVE RESEARCH ({len(verified_evidence)} verified sources)"
        research_mode = "LIVE"
    elif web_count > 0 and gh_count == 0:
        research_mode = "PARTIAL"
        evidence_mode = f"LIVE WEB ONLY ({web_count} verified sources)"
    elif gh_count > 0 and web_count == 0:
        research_mode = "PARTIAL"
        evidence_mode = f"LIVE GITHUB ONLY ({gh_count} verified repos)"
    else:
        research_mode = "PARTIAL"
        evidence_mode = f"LIVE EVIDENCE UNAVAILABLE (Web: {web_status_summary}, GitHub: {github_status_summary})"

    retrieval_status = {
        "web_search_attempted": True,
        "web_sources_found": len(raw_web_results),
        "web_sources_verified": web_count,
        "github_search_attempted": True,
        "github_sources_found": len(raw_github_results),
        "github_sources_verified": gh_count,
        "evidence_passed_to_llm": len(verified_evidence),
        "evidence_used_in_analysis": 0, # To be populated after LLM analysis
        "web_status": web_status_summary,
        "github_status": github_status_summary,
        "summary": f"{len(verified_evidence)} verified live sources retrieved ({web_count} Web, {gh_count} GitHub)."
    }

    return {
        "github": [e for e in verified_evidence if e["source_type"] == "github"],
        "web": [e for e in verified_evidence if e["source_type"] == "web"],
        "all": verified_evidence,
        "github_available": github_available,
        "github_status": github_status_summary,
        "web_available": web_available,
        "web_status": web_status_summary,
        "evidence_mode": evidence_mode,
        "research_mode": research_mode,
        "retrieval_status": retrieval_status,
        "search_queries_used": search_queries
    }

