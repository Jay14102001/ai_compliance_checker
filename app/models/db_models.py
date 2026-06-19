"""
╔══════════════════════════════════════════════════════════════╗
║       AI COMPLIANCE CHECKER - DATABASE MODELS                ║
║    SQLAlchemy ORM models for audit trail & documents         ║
╚══════════════════════════════════════════════════════════════╝
"""

from sqlalchemy import Column, Integer, String, Text, Float, DateTime, JSON, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class RiskLevel(str, enum.Enum):
    """Risk classification levels."""
    RED = "RED"
    AMBER = "AMBER"
    GREEN = "GREEN"


class DocumentStatus(str, enum.Enum):
    """Document processing status."""
    UPLOADED = "UPLOADED"
    PROCESSING = "PROCESSING"
    ANALYZED = "ANALYZED"
    REWRITTEN = "REWRITTEN"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class Document(Base):
    """Stores uploaded documents for compliance analysis."""

    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    file_type = Column(String(50))                          # email, pdf, chat, marketing
    original_text = Column(Text, nullable=False)            # Raw extracted text
    source = Column(String(100))                            # Source system/user
    status = Column(String(20), default=DocumentStatus.UPLOADED)
    uploaded_by = Column(String(100))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    analyses = relationship("ComplianceAnalysis", back_populates="document")
    audit_logs = relationship("AuditLog", back_populates="document")


class ComplianceAnalysis(Base):
    """Stores compliance analysis results for each document."""

    __tablename__ = "compliance_analyses"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)

    # --- Risk Scores ---
    composite_score = Column(Float, default=0.0)            # 0-100
    risk_level = Column(String(10))                         # RED / AMBER / GREEN
    severity_score = Column(Float, default=0.0)
    compliance_confidence = Column(Float, default=0.0)      # 0-1.0
    legal_risk_level = Column(String(20))

    # --- Violations Found ---
    total_violations = Column(Integer, default=0)
    high_violations = Column(Integer, default=0)
    medium_violations = Column(Integer, default=0)
    low_violations = Column(Integer, default=0)

    # --- Detailed Results (JSON) ---
    violations = Column(JSON)                               # List of violation objects
    entities_detected = Column(JSON)                        # NLP entities
    flagged_phrases = Column(JSON)                          # Risky phrases found
    rule_matches = Column(JSON)                             # Matched compliance rules

    # --- LLM Analysis ---
    llm_analysis = Column(Text)                             # GPT analysis output
    suggested_rewrites = Column(JSON)                       # Rewrite suggestions

    # --- Metadata ---
    analyzed_at = Column(DateTime(timezone=True), server_default=func.now())
    analysis_duration_ms = Column(Integer)                  # Processing time

    # Relationships
    document = relationship("Document", back_populates="analyses")


class AuditLog(Base):
    """Complete audit trail for regulatory compliance."""

    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"))
    action = Column(String(50), nullable=False)             # UPLOAD, ANALYZE, REWRITE, APPROVE
    performed_by = Column(String(100))
    details = Column(JSON)                                  # Action-specific details
    ip_address = Column(String(45))
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    document = relationship("Document", back_populates="audit_logs")