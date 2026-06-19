"""
Tests for NLP Engine - Entity extraction, phrase detection, claims
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.services.nlp_engine import NLPEngine


def test_entity_extraction_money():
    engine = NLPEngine()
    result = engine.analyze("The fund requires a minimum investment of $10,000.")
    entities = [e for e in result.entities if e.label == "MONEY"]
    assert len(entities) >= 1
    assert "$10,000" in [e.text for e in entities]


def test_entity_extraction_percentage():
    engine = NLPEngine()
    result = engine.analyze("We achieved 15% returns this quarter.")
    entities = [e for e in result.entities if e.label == "PERCENTAGE"]
    assert len(entities) >= 1


def test_entity_extraction_financial_product():
    engine = NLPEngine()
    result = engine.analyze("Consider investing in our mutual fund or ETF portfolio.")
    entities = [e for e in result.entities if e.label == "FINANCIAL_PRODUCT"]
    assert len(entities) >= 1


def test_risky_phrase_guaranteed_returns():
    engine = NLPEngine()
    result = engine.analyze("This fund offers guaranteed returns of 20% annually.")
    assert len(result.risky_phrases) >= 1
    assert any("guaranteed" in rp.phrase.lower() for rp in result.risky_phrases)


def test_risky_phrase_risk_free():
    engine = NLPEngine()
    result = engine.analyze("This is a completely risk-free investment opportunity.")
    assert len(result.risky_phrases) >= 1
    assert any(rp.category == "risk_misrepresentation" for rp in result.risky_phrases)


def test_risky_phrase_urgency():
    engine = NLPEngine()
    result = engine.analyze("Act now before this limited time offer expires!")
    assert len(result.risky_phrases) >= 1
    categories = [rp.category for rp in result.risky_phrases]
    assert "misleading_language" in categories


def test_no_risky_phrases_in_compliant_text():
    engine = NLPEngine()
    text = ("Past performance is not indicative of future results. "
            "All investments involve risk, including the potential loss of principal.")
    result = engine.analyze(text)
    assert len(result.risky_phrases) == 0


def test_financial_claims_detection():
    engine = NLPEngine()
    result = engine.analyze("Our fund will earn you 12% annual returns consistently.")
    assert len(result.financial_claims) >= 1


def test_category_classification():
    engine = NLPEngine()
    result = engine.analyze("Guaranteed profits with no risk and act now!")
    assert len(result.categories) >= 1
    assert "prohibited_claims" in result.categories or "risk_misrepresentation" in result.categories


def test_word_and_sentence_count():
    engine = NLPEngine()
    result = engine.analyze("Hello world. This is a test.")
    assert result.word_count == 6
    assert result.sentence_count >= 2


if __name__ == "__main__":
    tests = [
        test_entity_extraction_money,
        test_entity_extraction_percentage,
        test_entity_extraction_financial_product,
        test_risky_phrase_guaranteed_returns,
        test_risky_phrase_risk_free,
        test_risky_phrase_urgency,
        test_no_risky_phrases_in_compliant_text,
        test_financial_claims_detection,
        test_category_classification,
        test_word_and_sentence_count,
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