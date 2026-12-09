import os
from typing import Optional
from pydantic import BaseModel
from dotenv import load_dotenv

# Load environment variables from .env file if present
load_dotenv()

class Settings(BaseModel):
    anthropic_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None
    gemini_api_key: Optional[str] = None
    serper_api_key: Optional[str] = None
    tavily_api_key: Optional[str] = None
    github_token: Optional[str] = None
    provider_preference: str = "gemini"
    llm_provider: str = "gemini"
    web_search_provider: str = "auto"

def get_settings() -> Settings:
    llm_pref = (os.getenv("LLM_PROVIDER") or os.getenv("PROVIDER_PREFERENCE", "gemini")).lower()
    if llm_pref == "auto":
        llm_pref = "gemini"

    web_pref = (os.getenv("WEB_SEARCH_PROVIDER", "auto")).lower()
    
    return Settings(
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        gemini_api_key=os.getenv("GEMINI_API_KEY"),
        serper_api_key=os.getenv("SERPER_API_KEY"),
        tavily_api_key=os.getenv("TAVILY_API_KEY"),
        github_token=os.getenv("GITHUB_TOKEN"),
        provider_preference=llm_pref,
        llm_provider=llm_pref,
        web_search_provider=web_pref
    )

settings = get_settings()

def update_settings(new_settings: dict):
    global settings
    for key, val in new_settings.items():
        if hasattr(settings, key) and val is not None:
            setattr(settings, key, val)
    if "llm_provider" in new_settings:
        settings.provider_preference = str(new_settings["llm_provider"]).lower()
    if "provider_preference" in new_settings:
        settings.llm_provider = str(new_settings["provider_preference"]).lower()
    return settings
