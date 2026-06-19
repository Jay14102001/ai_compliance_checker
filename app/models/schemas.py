from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class TextAnalysisRequest(BaseModel):
    text: str = Field(..., min_length=10)
    source: Optional[str] = "manual_input"
    document_type: Optional[str] = "general"
    user_id: Optional[str] = None


class RewriteRequest(BaseModel):
    original_text: str
    violations: List[Dict[str, Any]]
    tone: Optional[str] = "balanced"
    regulation: Optional[str] = "SEC"


class ViolationDetail(BaseModel):
    rule_id: str
    rule_name: str
    severity: str
    flagged_text: str
    start_pos: Optional[int] = None
    end_pos: Optional[int] = None
    regulation: str
    explanation: str
    suggested_fix: Optional[str] = None


class EntityDetail(BaseModel):
    text: str
    label: str
    start: int
    end: int


class RiskScoreResponse(BaseModel):
    composite_score: float = Field(..., ge=0, le=100)
    risk_level: str
    severity_score: float
    compliance_confidence: float = Field(..., ge=0, le=1)
    legal_risk_level: str


class AnalysisResponse(BaseModel):
    document_id: Optional[str] = None
    status: str = "ANALYZED"
    risk_score: RiskScoreResponse
    total_violations: int
    violations: List[ViolationDetail]
    entities: List[EntityDetail]
    flagged_phrases: List[str]
    summary: str
    analysis_duration_ms: Optional[int] = None
    analyzed_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


class RewriteResponse(BaseModel):
    original_text: str
    rewritten_text: str
    changes_made: List[Dict[str, str]]
    compliance_improvement: str
    new_risk_estimate: Optional[str] = None


class AuditLogEntry(BaseModel):
    id: int
    document_id: Optional[str] = None
    action: str
    performed_by: Optional[str] = None
    details: Optional[Dict[str, Any]] = None
    timestamp: str


class AuditTrailResponse(BaseModel):
    document_id: str
    total_entries: int
    audit_logs: List[AuditLogEntry]