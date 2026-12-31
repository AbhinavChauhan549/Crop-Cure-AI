"""
Simple LLM client - uses Google Gemini by default.
"""

import os
from langchain_google_genai import ChatGoogleGenerativeAI
from config import get_config


_llm = None


def get_llm(provider=None, model=None, temperature=0.3, max_tokens=1000):
    global _llm
    if _llm:
        return _llm

    # Use config or defaults
    if get_config:
        provider = provider or get_config("llm.provider", "gemini")
        model = model or get_config("llm.model", "gemini-1.5-flash")
        api_key = os.getenv(get_config("llm.api_key_env", "GOOGLE_API_KEY"), "")
    else:
        provider = provider or os.getenv("LLM_PROVIDER", "gemini")
        model = model or os.getenv("LLM_MODEL", "gemini-1.5-flash")
        api_key = os.getenv("GOOGLE_API_KEY", "")

    print(f"LLM: {provider}/{model}")

    if provider in ("gemini", "google"):
        _llm = ChatGoogleGenerativeAI(
            model=model, temperature=temperature,
            max_output_tokens=max_tokens, api_key=api_key
        )
    else:
        raise ValueError(f"Only 'gemini' supported, got: {provider}")

    return _llm


def reset_llm():
    global _llm
    _llm = None


class MockLLM:
    """Mock LLM for testing without API key."""

    def invoke(self, messages):
        from langchain_core.messages import AIMessage
        text = messages[-1].content if messages else ""
        if "Diagnosis:" in text:
            d = text.split("Diagnosis:")[1].split("\n")[0].strip()
            return AIMessage(content=f"""Summary: {d} is a common plant disease. Early detection and management minimize losses.

Organic: Remove affected leaves; Apply neem oil; Improve air circulation
Chemical: Use approved fungicides per label; Rotate chemical classes
Prevention: Resistant varieties; Crop rotation; Proper spacing; Avoid overhead watering
Expert: Consult local agricultural officer for severe cases.
Severity: Moderate
Sources: PlantVillage, University Extension""")
        return AIMessage(content="Mock: " + text[:50])


def get_mock_llm():
    return MockLLM()