"""
╔══════════════════════════════════════════════════════════════╗
║       AI COMPLIANCE CHECKER - RULE ENGINE                    ║
║    JSON-based compliance rules validation engine             ║
╚══════════════════════════════════════════════════════════════╝
"""

import json
import re
import os
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field


@dataclass
class RuleMatch:
    """Represents a matched compliance rule violation."""
    rule_id: str
    rule_name: str
    category: str
    severity: str
    regulation: str
    explanation: str
    flagged_text: str
    start_pos: int
    end_pos: int
    trigger_matched: str
    disclosure_required: str
    suggested_fix: Optional[str] = None


class ComplianceRuleEngine:
    """
    Compliance Rule Engine that validates text against SEC/FINRA rules.
    Rules are loaded from a JSON configuration file.
    """

    def __init__(self, rules_file: str = None):
        """
        Initialize the rule engine.
        
        Args:
            rules_file: Path to the compliance rules JSON file.
        """
        if rules_file is None:
            rules_file = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                "rules",
                "compliance_rules.json"
            )
        
        self.rules = self._load_rules(rules_file)
        self.rule_count = len(self.rules)

    def _load_rules(self, rules_file: str) -> List[Dict[str, Any]]:
        """Load compliance rules from JSON file."""
        try:
            with open(rules_file, "r") as f:
                data = json.load(f)
            return data.get("rules", [])
        except FileNotFoundError:
            print(f"⚠️ Rules file not found: {rules_file}. Using empty ruleset.")
            return []
        except json.JSONDecodeError:
            print(f"⚠️ Invalid JSON in rules file: {rules_file}.")
            return []

    def validate(self, text: str) -> List[RuleMatch]:
        """
        Validate text against all compliance rules.
        
        Args:
            text: The text to validate.
            
        Returns:
            List of RuleMatch objects for each violation found.
        """
        violations = []
        text_lower = text.lower()

        for rule in self.rules:
            rule_violations = self._check_rule(text, text_lower, rule)
            violations.extend(rule_violations)

        # Sort by severity (high first) then by position
        severity_order = {"high": 0, "medium": 1, "low": 2}
        violations.sort(key=lambda v: (severity_order.get(v.severity, 3), v.start_pos))

        return violations

    def _check_rule(self, text: str, text_lower: str, rule: Dict) -> List[RuleMatch]:
        """Check a single rule against the text."""
        matches = []
        
        for trigger in rule.get("triggers", []):
            trigger_lower = trigger.lower()
            
            # Find all occurrences of the trigger phrase
            start = 0
            while True:
                pos = text_lower.find(trigger_lower, start)
                if pos == -1:
                    break
                
                end_pos = pos + len(trigger)
                
                # Get the actual text from the original (preserving case)
                flagged = text[pos:end_pos]
                
                # Get surrounding context for the suggested fix
                context_start = max(0, pos - 30)
                context_end = min(len(text), end_pos + 30)
                context = text[context_start:context_end]
                
                matches.append(RuleMatch(
                    rule_id=rule["rule_id"],
                    rule_name=rule["name"],
                    category=rule["category"],
                    severity=rule["severity"],
                    regulation=rule["regulation"],
                    explanation=rule["explanation"],
                    flagged_text=flagged,
                    start_pos=pos,
                    end_pos=end_pos,
                    trigger_matched=trigger,
                    disclosure_required=rule.get("disclosure_required", ""),
                    suggested_fix=self._generate_basic_fix(flagged, rule)
                ))
                
                start = end_pos  # Move past this match

        return matches

    def _generate_basic_fix(self, flagged_text: str, rule: Dict) -> str:
        """Generate a basic compliance fix suggestion."""
        fix_map = {
            "prohibited_claims": f"Remove \"{flagged_text}\". {rule.get('disclosure_required', '')}",
            "risk_misrepresentation": f"Replace \"{flagged_text}\" with appropriate risk language. {rule.get('disclosure_required', '')}",
            "misleading_language": f"Rephrase \"{flagged_text}\" to be balanced and factual. {rule.get('disclosure_required', '')}",
            "performance_claims": f"Substantiate or remove \"{flagged_text}\". Add required disclaimers: {rule.get('disclosure_required', '')}",
            "missing_disclosure": f"Add disclosure after \"{flagged_text}\": {rule.get('disclosure_required', '')}",
        }
        return fix_map.get(rule.get("category", ""), f"Review \"{flagged_text}\" for compliance.")

    def check_missing_disclosures(self, text: str) -> List[Dict[str, str]]:
        """
        Check if required disclosures are missing from the text.
        
        Returns:
            List of missing disclosures that should be added.
        """
        missing = []
        text_lower = text.lower()

        # Standard disclosures to check
        required_disclosures = [
            {
                "condition_keywords": ["return", "performance", "yield", "growth", "gain"],
                "disclosure": "Past performance is not indicative of future results.",
                "regulation": "SEC Rule 482"
            },
            {
                "condition_keywords": ["invest", "securities", "fund", "portfolio"],
                "disclosure": "Investments are subject to market risk, including possible loss of principal.",
                "regulation": "FINRA Rule 2210"
            },
            {
                "condition_keywords": ["tax", "tax-free", "tax benefit"],
                "disclosure": "Tax benefits may vary. Consult a qualified tax professional.",
                "regulation": "IRS Guidelines"
            },
        ]

        for disc in required_disclosures:
            # Check if any condition keyword is present
            has_keyword = any(kw in text_lower for kw in disc["condition_keywords"])
            
            if has_keyword:
                # Check if disclosure (or similar text) is already present
                disclosure_lower = disc["disclosure"].lower()
                key_phrase = disclosure_lower[:40]  # Check first 40 chars
                
                if key_phrase not in text_lower:
                    missing.append({
                        "disclosure": disc["disclosure"],
                        "regulation": disc["regulation"],
                        "reason": f"Text mentions keywords related to {', '.join(disc['condition_keywords'])} but lacks required disclosure."
                    })

        return missing

    def get_rules_by_category(self, category: str) -> List[Dict]:
        """Get all rules in a specific category."""
        return [r for r in self.rules if r.get("category") == category]

    def get_rule_by_id(self, rule_id: str) -> Optional[Dict]:
        """Get a specific rule by its ID."""
        for r in self.rules:
            if r.get("rule_id") == rule_id:
                return r
        return None