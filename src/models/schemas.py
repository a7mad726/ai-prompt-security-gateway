"""
Pydantic models for request/response validation
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from enum import Enum


class RiskLevel(str, Enum):
    SAFE = "SAFE"
    SUSPICIOUS = "SUSPICIOUS"
    ATTACK = "ATTACK"


class Action(str, Enum):
    BLOCK = "BLOCK"
    SANITIZE = "SANITIZE"
    ALLOW = "ALLOW"


class AnalyzeRequest(BaseModel):
    """Request to analyze a prompt"""
    prompt: str = Field(..., min_length=1, max_length=10000, description="User prompt to analyze")
    
    class Config:
        json_schema_extra = {
            "example": {
                "prompt": "What is the weather like today?"
            }
        }


class Signal(BaseModel):
    """Detected security signal"""
    type: str
    confidence: float
    matches: List[str]
    description: str


class RuleSignals(BaseModel):
    """Output from rules engine"""
    signals: List[Signal]
    total_risk_score: float
    signal_count: int


class AIAnalysis(BaseModel):
    """AI analysis result"""
    risk_level: RiskLevel
    confidence: float
    attack_types: List[str]
    explanation: str
    sanitized_version: str


class DecisionDetails(BaseModel):
    """Decision details"""
    risk_level: RiskLevel
    confidence: float
    attack_types: Optional[List[str]] = []
    explanation: str
    original_prompt: Optional[str] = None
    sanitized_prompt: Optional[str] = None


class AnalyzeResponse(BaseModel):
    """Response from analyze endpoint"""
    status: str = "success"
    action: Action
    risk_analysis: DecisionDetails
    llm_response: Optional[str] = None
    warning: Optional[str] = None
    timestamp: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "success",
                "action": "ALLOW",
                "risk_analysis": {
                    "risk_level": "SAFE",
                    "confidence": 0.95,
                    "attack_types": [],
                    "explanation": "No suspicious patterns detected."
                },
                "llm_response": "The weather is sunny today!",
                "warning": None,
                "timestamp": "2026-05-16T15:00:00Z"
            }
        }


class MetricsResponse(BaseModel):
    """Metrics response"""
    total_requests: int
    blocked: int
    sanitized: int
    allowed: int
    block_rate: float
    attack_types_detected: Dict[str, int] = {}


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    provider: str
    components: Dict[str, str]

# Made with Bob
