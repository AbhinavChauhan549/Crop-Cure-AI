"""
Simple state definitions for the LangGraph agent.
"""

from typing import TypedDict, List, Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum


class Severity(Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class Prediction:
    crop: str
    disease: str
    confidence: float
    healthy: bool
    confident: bool


@dataclass
class Advice:
    disease: str
    crop: str
    summary: str
    organic: List[str]
    chemical: List[str]
    prevention: List[str]
    expert: str
    sources: List[str]
    severity: Severity = Severity.MODERATE


class State(TypedDict):
    image_bytes: Optional[bytes]
    crop_hint: Optional[str]
    location_hint: Optional[str]
    prediction: Optional[Prediction]
    advice: Optional[Advice]
    needs_clearer: bool
    threshold: float
    error: Optional[str]
    messages: List[Dict[str, str]]


def initial_state(image_bytes=None, crop_hint=None, location_hint=None, threshold=0.7):
    return State(
        image_bytes=image_bytes, crop_hint=crop_hint, location_hint=location_hint,
        prediction=None, advice=None, needs_clearer=False,
        threshold=threshold, error=None, messages=[]
    )