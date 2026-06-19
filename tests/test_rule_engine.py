"""
Tests for Compliance Rule Engine
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.services.rule_engine import ComplianceRuleEngine


def test_rules_loaded():
    engine = ComplianceRuleEngine()
    assert engine.rule_count >= 10, f"Expected at least 10 rules, got {engine.rule_count}"


def test_guaranteed_returns_violation():
    engine = ComplianceRuleEngine()
    violations = engine.validate("We offer guaranteed returns on all investments.")
    assert len(violations) >= 1
    assert any(v.rule_id == "R001" for v in violations)


def test_risk_free_violation():
    engine = ComplianceRuleEngine()
    violations = engine.validate("This is a risk-free investment with zero risk.")
    assert len(violations) >= 1
    assert any(v.severity == "high" for v in violations)


def test_no_loss_violation():
    engine = ComplianceRuleEngine()
    violations = engine.validate("You can never lose money with our strategy.")
    assert len(violations) >= 1


def test_urgency_language():
    engine = ComplianceRuleEngine()
    violations = engine.validate("Act now! This is a limited time offer - don't miss out!")
    assert len(violations) >= 1
    assert any(v.category == "misleading_language" for v in violations)


def test_insider_info_violation():
    engine = ComplianceRuleEngine()
    violations = engine.validate("Based on insider information, we recommend buying now.")
    assert len(violations) >= 1
    assert any(v.severity == "high" for v in violations)


def test_compliant_text_no_violations():
    engine = ComplianceRuleEngine()
    text = ("We present our growth portfolio. Past performance is not indicative "
            "of future results. All investments involve risk.")
    violations = engine.validate(text)
    assert len(violations) == 0, f"Expected 0 violations, got {len(violations)}"


def test_violations_sorted_by_severity():
    engine = ComplianceRuleEngine()
    violations = engine.validate(
        "Guaranteed returns with zero risk. Act now for this limited time offer!"
    )
    if len(violations) >= 2:
        severity_order = {"high": 0, "medium": 1, "low": 2}
        for i in range(len(violations) - 1):
            assert severity_order[violations[i].severity] <= severity_order[violations[i+1].severity]


def test_missing_disclosures():
    engine = ComplianceRuleEngine()
    missing = engine.check_missing_disclosures("Our fund has excellent returns and strong growth.")
    assert len(missing) >= 1


def test_get_rule_by_id():
    engine = ComplianceRuleEngine()
    rule = engine.get_rule_by_id("R001")
    assert rule is not None
    assert rule["name"] == "No Guaranteed Returns"


def test_get_rules_by_category():
    engine = ComplianceRuleEngine()
    rules = engine.get_rules_by_category("prohibited_claims")
    assert len(rules) >= 3


if __name__ == "__main__":
    tests = [
        test_rules_loaded,
        test_guaranteed_returns_violation,
        test_risk_free_violation,
        test_no_loss_violation,
        test_urgency_language,
        test_insider_info_violation,
        test_compliant_text_no_violations,
        test_violations_sorted_by_severity,
        test_missing_disclosures,
        test_get_rule_by_id,
        test_get_rules_by_category,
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