"""
Tests for API Endpoints using FastAPI TestClient
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    assert "AI Compliance Checker" in response.json()["service"]


def test_health_check():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "services" in data


def test_analyze_non_compliant_text():
    response = client.post("/api/analyze", json={
        "text": "Invest now for guaranteed high returns with zero risk! Act now before this limited time offer expires!",
        "source": "test",
        "document_type": "email"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["total_violations"] >= 1
    assert data["risk_score"]["risk_level"] in ["RED", "AMBER", "GREEN"]
    assert data["risk_score"]["composite_score"] > 0
    assert len(data["violations"]) >= 1


def test_analyze_compliant_text():
    response = client.post("/api/analyze", json={
        "text": "We present our growth portfolio. Past performance is not indicative of future results. All investments involve risk, including potential loss of principal. Please consult your financial advisor.",
        "source": "test",
        "document_type": "advisory"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["total_violations"] == 0
    assert data["risk_score"]["risk_level"] == "GREEN"


def test_analyze_text_too_short():
    response = client.post("/api/analyze", json={
        "text": "Short",
        "source": "test"
    })
    assert response.status_code == 422  # Validation error


def test_rewrite_endpoint():
    response = client.post("/api/rewrite", json={
        "original_text": "Guaranteed high returns with zero risk!",
        "violations": [
            {"rule_name": "No Guaranteed Returns", "flagged_text": "Guaranteed high returns", "severity": "high"}
        ],
        "tone": "balanced",
        "regulation": "SEC"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["original_text"] != data["rewritten_text"]
    assert len(data["changes_made"]) >= 1


def test_list_rules():
    response = client.get("/api/rules")
    assert response.status_code == 200
    data = response.json()
    assert data["total_rules"] >= 10
    assert len(data["rules"]) >= 10


def test_list_rules_by_category():
    response = client.get("/api/rules", params={"category": "prohibited_claims"})
    assert response.status_code == 200
    data = response.json()
    assert data["total_rules"] >= 1
    for rule in data["rules"]:
        assert rule["category"] == "prohibited_claims"


def test_list_documents():
    response = client.get("/api/documents")
    assert response.status_code == 200
    data = response.json()
    assert "total_documents" in data


def test_audit_trail_not_found():
    response = client.get("/api/audit/NONEXIST")
    assert response.status_code == 404


def test_full_workflow():
    """End-to-end: Analyze -> Get Score -> Get Audit"""
    # Step 1: Analyze
    analyze_resp = client.post("/api/analyze", json={
        "text": "Guaranteed returns with no risk. Act now for this exclusive opportunity!",
        "source": "e2e_test"
    })
    assert analyze_resp.status_code == 200
    doc_id = analyze_resp.json()["document_id"]
    
    # Step 2: Get Score
    score_resp = client.get(f"/api/score/{doc_id}")
    assert score_resp.status_code == 200
    assert score_resp.json()["risk_level"] in ["RED", "AMBER", "GREEN"]
    
    # Step 3: Get Audit
    audit_resp = client.get(f"/api/audit/{doc_id}")
    assert audit_resp.status_code == 200
    assert audit_resp.json()["total_entries"] >= 1


if __name__ == "__main__":
    tests = [
        test_root_endpoint,
        test_health_check,
        test_analyze_non_compliant_text,
        test_analyze_compliant_text,
        test_analyze_text_too_short,
        test_rewrite_endpoint,
        test_list_rules,
        test_list_rules_by_category,
        test_list_documents,
        test_audit_trail_not_found,
        test_full_workflow,
    ]
    
    passed = 0
    failed = 0
    for test in tests:
        try:
            test()
            print(f"  PASS: {test.__name__}")
            passed += 1
        except AssertionError as e:
            print(f"  FAIL: {test.__name__} - {e}")
            failed += 1
        except Exception as e:
            print(f"  ERROR: {test.__name__} - {e}")
            failed += 1
    
    print(f"\nResults: {passed} passed, {failed} failed out of {len(tests)}")