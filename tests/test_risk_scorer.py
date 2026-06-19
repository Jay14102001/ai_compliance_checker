"""
Tests for Risk Scorer
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.services.risk_scorer import RiskScorer


def test_green_score_no_violations():
    scorer = RiskScorer()
    result = scorer.calculate_score([], [], 100)
    assert result.risk_level == "GREEN"
    assert result.composite_score < 40


def test_red_score_high_violations():
    scorer = RiskScorer()
    violations = [
        {"severity": "high", "category": "prohibited_claims"},
        {"severity": "high", "category": "prohibited_claims"},
        {"severity": "high", "category": "risk_misrepresentation"},
    ]
    result = scorer.calculate_score(violations, [], 100)
    assert result.risk_level == "RED"
    assert result.composite_score >= 70


def test_amber_score_medium_violations():
    scorer = RiskScorer()
    violations = [
        {"severity": "medium", "category": "misleading_language"},
        {"severity": "medium", "category": "missing_disclosure"},
    ]
    result = scorer.calculate_score(violations, [], 100)
    assert result.risk_level in ["AMBER", "GREEN"]


def test_composite_score_capped_at_100():
    scorer = RiskScorer()
    violations = [
        {"severity": "high", "category": "prohibited_claims"},
    ] * 10
    result = scorer.calculate_score(violations, [], 100)
    assert result.composite_score <= 100


def test_missing_disclosure_penalty():
    scorer = RiskScorer()
    disclosures = [
        {"disclosure": "Past performance...", "regulation": "SEC"},
        {"disclosure": "Risk of loss...", "regulation": "FINRA"},
    ]
    result_with = scorer.calculate_score([], disclosures, 100)
    result_without = scorer.calculate_score([], [], 100)
    assert result_with.composite_score > result_without.composite_score


def test_compliance_confidence_range():
    scorer = RiskScorer()
    violations = [{"severity": "high", "category": "prohibited_claims"}]
    result = scorer.calculate_score(violations, [], 100)
    assert 0 <= result.compliance_confidence <= 1


def test_legal_risk_level_critical():
    scorer = RiskScorer()
    violations = [
        {"severity": "high", "category": "prohibited_claims"},
        {"severity": "high", "category": "risk_misrepresentation"},
        {"severity": "high", "category": "prohibited_claims"},
        {"severity": "high", "category": "prohibited_claims"},
    ]
    result = scorer.calculate_score(violations, [], 100)
    assert "Critical" in result.legal_risk_level or "High" in result.legal_risk_level


def test_breakdown_present():
    scorer = RiskScorer()
    violations = [{"severity": "medium", "category": "misleading_language"}]
    result = scorer.calculate_score(violations, [], 100)
    assert "total_violations" in result.breakdown
    assert result.breakdown["total_violations"] == 1


def test_risk_summary():
    scorer = RiskScorer()
    violations = [{"severity": "high", "category": "prohibited_claims"}]
    result = scorer.calculate_score(violations, [], 100)
    summary = scorer.get_risk_summary(result)
    assert "Risk Level" in summary
    assert result.risk_level in summary


if __name__ == "__main__":
    tests = [
        test_green_score_no_violations,
        test_red_score_high_violations,
        test_amber_score_medium_violations,
        test_composite_score_capped_at_100,
        test_missing_disclosure_penalty,
        test_compliance_confidence_range,
        test_legal_risk_level_critical,
        test_breakdown_present,
        test_risk_summary,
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