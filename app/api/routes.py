from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from typing import Optional, Dict, Any, List
import time
import traceback

from app.models.schemas import (
    TextAnalysisRequest, RewriteRequest, AnalysisResponse, RewriteResponse,
    RiskScoreResponse, ViolationDetail, EntityDetail, AuditLogEntry, AuditTrailResponse,
)
from app.services.nlp_engine import NLPEngine
from app.services.rule_engine import ComplianceRuleEngine
from app.services.risk_scorer import RiskScorer
from app.services.llm_rewriter import LLMRewriter
from app.utils.helpers import generate_id, get_timestamp

router = APIRouter(prefix="/api", tags=["Compliance"])

# Initialize services
print("[INIT] Initializing services...")
nlp_engine = NLPEngine()
print("[INIT] NLPEngine OK")
rule_engine = ComplianceRuleEngine()
print(f"[INIT] RuleEngine OK ({rule_engine.rule_count} rules)")
risk_scorer = RiskScorer()
print("[INIT] RiskScorer OK")
llm_rewriter = LLMRewriter(mock_mode=True)
print(f"[INIT] LLMRewriter OK (mock={llm_rewriter.mock_mode})")

# In-memory stores
documents_store: Dict[str, Dict] = {}
analyses_store: Dict[str, Dict] = {}
audit_store: Dict[str, List[Dict]] = {}


def _audit(doc_id, action, details=None, user="system"):
    if doc_id not in audit_store:
        audit_store[doc_id] = []
    audit_store[doc_id].append({
        "id": len(audit_store[doc_id]) + 1, "document_id": doc_id,
        "action": action, "performed_by": user,
        "details": details or {}, "timestamp": get_timestamp()
    })


@router.get("/health")
async def health_check():
    return {
        "status": "healthy", "service": "AI Compliance Checker",
        "timestamp": get_timestamp(),
        "services": {
            "nlp_engine": "active",
            "rule_engine": f"active ({rule_engine.rule_count} rules)",
            "risk_scorer": "active",
            "llm_rewriter": f"active (mock={llm_rewriter.mock_mode})"
        },
        "documents_analyzed": len(analyses_store)
    }


@router.post("/upload")
async def upload_document(text: str = Form(None), file: UploadFile = File(None),
                          source: str = Form("manual"), document_type: str = Form("general"),
                          user_id: str = Form("anonymous")):
    content, filename = "", "manual_input.txt"
    if file:
        filename = file.filename
        raw = await file.read()
        content = raw.decode("utf-8", errors="replace")
    elif text:
        content = text
    else:
        raise HTTPException(400, "Provide text or file.")
    if len(content.strip()) < 10:
        raise HTTPException(400, "Text must be at least 10 characters.")
    doc_id = generate_id()
    documents_store[doc_id] = {"id": doc_id, "filename": filename, "original_text": content,
                                "status": "UPLOADED", "created_at": get_timestamp(),
                                "word_count": len(content.split())}
    _audit(doc_id, "UPLOAD", {"filename": filename}, user_id)
    return {"document_id": doc_id, "status": "UPLOADED", "filename": filename,
            "word_count": len(content.split())}


@router.post("/analyze")
async def analyze_text(request: TextAnalysisRequest):
    """Full compliance analysis with debug logging."""
    start_time = time.time()
    text = request.text
    doc_id = generate_id()

    try:
        print(f"\n{'='*50}")
        print(f"[ANALYZE] Doc: {doc_id} | Text: {len(text)} chars")

        # Step 1: NLP
        print("[ANALYZE] Step 1: NLP processing...")
        nlp_result = nlp_engine.analyze(text)
        print(f"[ANALYZE]   Entities: {len(nlp_result.entities)}, Risky: {len(nlp_result.risky_phrases)}")

        # Step 2: Rule Engine
        print("[ANALYZE] Step 2: Rule engine validation...")
        rule_violations = rule_engine.validate(text)
        print(f"[ANALYZE]   Rule violations: {len(rule_violations)}")
        for v in rule_violations[:5]:
            print(f"[ANALYZE]     - {v.rule_name}: '{v.flagged_text}'")

        # Step 3: Missing disclosures
        print("[ANALYZE] Step 3: Checking disclosures...")
        missing_disc = rule_engine.check_missing_disclosures(text)
        print(f"[ANALYZE]   Missing disclosures: {len(missing_disc)}")

        # Step 4: LLM Analysis
        print("[ANALYZE] Step 4: LLM analysis...")
        llm_result = llm_rewriter.analyze_compliance(text)
        print(f"[ANALYZE]   LLM: {llm_result.summary[:60]}...")

        # Step 5: Risk Scoring
        print("[ANALYZE] Step 5: Risk scoring...")
        v_for_score = [{"severity": v.severity, "category": v.category} for v in rule_violations]
        risk = risk_scorer.calculate_score(v_for_score, missing_disc, len(text))
        print(f"[ANALYZE]   Score: {risk.composite_score}/100 | Level: {risk.risk_level}")

        # Step 6: Build response
        print("[ANALYZE] Step 6: Building response...")

        violations = []
        for v in rule_violations:
            violations.append(ViolationDetail(
                rule_id=v.rule_id, rule_name=v.rule_name, severity=v.severity,
                flagged_text=v.flagged_text, start_pos=v.start_pos, end_pos=v.end_pos,
                regulation=v.regulation, explanation=v.explanation,
                suggested_fix=v.suggested_fix
            ))

        entities = []
        for e in nlp_result.entities:
            entities.append(EntityDetail(
                text=e.text, label=e.label, start=e.start, end=e.end
            ))

        risk_resp = RiskScoreResponse(
            composite_score=risk.composite_score,
            risk_level=risk.risk_level,
            severity_score=risk.severity_score,
            compliance_confidence=risk.compliance_confidence,
            legal_risk_level=risk.legal_risk_level
        )

        flagged = [rp.phrase for rp in nlp_result.risky_phrases]

        summary = llm_result.summary
        if missing_disc:
            summary += f" Missing {len(missing_disc)} required disclosure(s)."

        elapsed = int((time.time() - start_time) * 1000)

        # Store results
        analyses_store[doc_id] = {"risk_score": risk, "violations_count": len(violations)}
        documents_store[doc_id] = {"id": doc_id, "original_text": text, "status": "ANALYZED",
                                    "created_at": get_timestamp()}
        _audit(doc_id, "ANALYZE", {
            "violations": len(violations), "risk_level": risk.risk_level,
            "score": risk.composite_score, "duration_ms": elapsed
        })

        response = AnalysisResponse(
            document_id=doc_id,
            status="ANALYZED",
            risk_score=risk_resp,
            total_violations=len(violations),
            violations=violations,
            entities=entities,
            flagged_phrases=flagged,
            summary=summary,
            analysis_duration_ms=elapsed,
        )

        print(f"[ANALYZE] DONE in {elapsed}ms | {len(violations)} violations | {risk.risk_level}")
        print(f"{'='*50}")

        return response

    except Exception as e:
        print(f"[ANALYZE] ERROR: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/score/{doc_id}")
async def get_risk_score(doc_id: str):
    if doc_id not in analyses_store:
        raise HTTPException(404, f"No analysis for: {doc_id}")
    rs = analyses_store[doc_id]["risk_score"]
    return {"document_id": doc_id, "composite_score": rs.composite_score, "risk_level": rs.risk_level,
            "severity_score": rs.severity_score, "compliance_confidence": rs.compliance_confidence,
            "legal_risk_level": rs.legal_risk_level, "breakdown": rs.breakdown,
            "summary": risk_scorer.get_risk_summary(rs)}


@router.post("/rewrite")
async def rewrite_text(request: RewriteRequest):
    try:
        result = llm_rewriter.rewrite_compliant(
            request.original_text, request.violations, request.tone, request.regulation
        )
        return RewriteResponse(
            original_text=result.original_text,
            rewritten_text=result.rewritten_text,
            changes_made=result.changes_made,
            compliance_improvement=result.compliance_improvement,
            new_risk_estimate=result.new_risk_estimate
        )
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(500, f"Rewrite failed: {str(e)}")


@router.get("/audit/{doc_id}")
async def get_audit_trail(doc_id: str):
    if doc_id not in audit_store:
        raise HTTPException(404, f"No audit trail for: {doc_id}")
    logs = audit_store[doc_id]
    return AuditTrailResponse(
        document_id=doc_id, total_entries=len(logs),
        audit_logs=[AuditLogEntry(**log) for log in logs]
    )


@router.get("/rules")
async def list_rules(category: Optional[str] = None):
    rules = rule_engine.get_rules_by_category(category) if category else rule_engine.rules
    return {"total_rules": len(rules), "rules": rules}


@router.get("/documents")
async def list_documents():
    return {"total_documents": len(documents_store),
            "documents": [{"id": d["id"], "status": d.get("status", "")} for d in documents_store.values()]}