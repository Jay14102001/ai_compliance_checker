"""
╔══════════════════════════════════════════════════════════════╗
║       AI COMPLIANCE CHECKER - RISK SCORER                    ║
║    Composite risk scoring with RED/AMBER/GREEN classification║
╚══════════════════════════════════════════════════════════════╝
"""

from typing import List, Dict, Any
from dataclasses import dataclass


@dataclass
class RiskScore:
    """Complete risk score assessment."""
    composite_score: float       # 0-100
    risk_level: str              # RED, AMBER, GREEN
    severity_score: float        # Weighted severity
    compliance_confidence: float # 0-1.0 confidence
    legal_risk_level: str        # Critical, High, Moderate, Low, Minimal
    breakdown: Dict[str, Any]    # Score breakdown details


class RiskScorer:
    """
    Risk scoring engine that computes a composite compliance risk score.
    
    Scoring Logic:
        - Composite Score (0-100) based on:
            • Violation severity weights (high=30, medium=15, low=5)
            • Category multipliers (prohibited_claims=1.5, risk_misrepresentation=1.3, etc.)
            • Volume penalty (more violations = higher risk)
            • Missing disclosure penalty (+10 per missing disclosure)
        
        - Risk Level Classification:
            • RED: score >= 70 (Critical compliance risk)
            • AMBER: 40 <= score < 70 (Moderate compliance risk)
            • GREEN: score < 40 (Low compliance risk)
    """

    # Severity weights (points per violation)
    SEVERITY_WEIGHTS = {
        "high": 30,
        "medium": 15,
        "low": 5
    }

    # Category risk multipliers
    CATEGORY_MULTIPLIERS = {
        "prohibited_claims": 1.5,
        "risk_misrepresentation": 1.3,
        "performance_claims": 1.2,
        "misleading_language": 1.1,
        "missing_disclosure": 1.0,
    }

    # Risk level thresholds
    RED_THRESHOLD = 70
    AMBER_THRESHOLD = 40

    def __init__(self):
        pass

    def calculate_score(
        self,
        violations: List[Dict[str, Any]],
        missing_disclosures: List[Dict[str, str]] = None,
        text_length: int = 0
    ) -> RiskScore:
        """
        Calculate the composite compliance risk score.
        
        Args:
            violations: List of violation dicts with 'severity' and 'category'.
            missing_disclosures: List of missing disclosure items.
            text_length: Length of the original text (for normalization).
            
        Returns:
            RiskScore with complete breakdown.
        """
        if missing_disclosures is None:
            missing_disclosures = []

        # --- Step 1: Calculate raw severity score ---
        raw_severity = 0.0
        severity_breakdown = {"high": 0, "medium": 0, "low": 0}
        category_scores = {}

        for v in violations:
            severity = v.get("severity", "low")
            category = v.get("category", "general")
            
            # Base weight
            weight = self.SEVERITY_WEIGHTS.get(severity, 5)
            
            # Category multiplier
            multiplier = self.CATEGORY_MULTIPLIERS.get(category, 1.0)
            
            # Weighted score
            weighted = weight * multiplier
            raw_severity += weighted
            
            # Track counts
            severity_breakdown[severity] = severity_breakdown.get(severity, 0) + 1
            category_scores[category] = category_scores.get(category, 0) + weighted

        # --- Step 2: Missing disclosure penalty ---
        disclosure_penalty = len(missing_disclosures) * 10

        # --- Step 3: Volume penalty (diminishing returns) ---
        total_violations = len(violations)
        volume_penalty = min(total_violations * 3, 20)  # Cap at 20

        # --- Step 4: Calculate composite score (cap at 100) ---
        raw_score = raw_severity + disclosure_penalty + volume_penalty
        composite_score = min(round(raw_score, 1), 100.0)

        # --- Step 5: Determine risk level ---
        if composite_score >= self.RED_THRESHOLD:
            risk_level = "RED"
        elif composite_score >= self.AMBER_THRESHOLD:
            risk_level = "AMBER"
        else:
            risk_level = "GREEN"

        # --- Step 6: Compliance confidence ---
        # Higher violations = lower confidence in compliance
        if total_violations == 0:
            compliance_confidence = 0.95  # Very confident (compliant)
        else:
            compliance_confidence = max(0.05, round(1.0 - (composite_score / 120), 2))

        # --- Step 7: Legal risk level ---
        legal_risk = self._determine_legal_risk(
            composite_score, severity_breakdown, violations
        )

        # --- Build breakdown ---
        breakdown = {
            "raw_severity_score": round(raw_severity, 1),
            "disclosure_penalty": disclosure_penalty,
            "volume_penalty": volume_penalty,
            "severity_counts": severity_breakdown,
            "category_scores": {k: round(v, 1) for k, v in category_scores.items()},
            "missing_disclosures_count": len(missing_disclosures),
            "total_violations": total_violations,
            "scoring_formula": "composite = severity_weighted + disclosure_penalty + volume_penalty (capped at 100)"
        }

        return RiskScore(
            composite_score=composite_score,
            risk_level=risk_level,
            severity_score=round(raw_severity, 1),
            compliance_confidence=compliance_confidence,
            legal_risk_level=legal_risk,
            breakdown=breakdown
        )

    def _determine_legal_risk(
        self,
        score: float,
        severity_counts: Dict[str, int],
        violations: List[Dict]
    ) -> str:
        """Determine the legal risk level based on score and violation types."""
        
        # Check for critical violations (insider info, fraud indicators)
        critical_categories = {"prohibited_claims", "risk_misrepresentation"}
        has_critical = any(
            v.get("category") in critical_categories and v.get("severity") == "high"
            for v in violations
        )

        if score >= 90 or (has_critical and severity_counts.get("high", 0) >= 3):
            return "Critical - Immediate legal review required"
        elif score >= 70 or severity_counts.get("high", 0) >= 2:
            return "High - Legal consultation recommended"
        elif score >= 50:
            return "Moderate - Compliance review needed"
        elif score >= 25:
            return "Low - Minor adjustments recommended"
        else:
            return "Minimal - Content appears compliant"

    def get_risk_summary(self, risk_score: RiskScore) -> str:
        """Generate a human-readable risk summary."""
        emoji_map = {"RED": "🔴", "AMBER": "🟡", "GREEN": "🟢"}
        emoji = emoji_map.get(risk_score.risk_level, "⚪")
        
        summary = (
            f"{emoji} Risk Level: {risk_score.risk_level} "
            f"(Score: {risk_score.composite_score}/100)\n"
            f"   Legal Risk: {risk_score.legal_risk_level}\n"
            f"   Compliance Confidence: {risk_score.compliance_confidence:.0%}\n"
            f"   Violations: {risk_score.breakdown['total_violations']} "
            f"(High: {risk_score.breakdown['severity_counts'].get('high', 0)}, "
            f"Medium: {risk_score.breakdown['severity_counts'].get('medium', 0)}, "
            f"Low: {risk_score.breakdown['severity_counts'].get('low', 0)})"
        )
        return summary