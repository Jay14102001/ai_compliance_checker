import os, re, json
from typing import List, Dict, Any
from dataclasses import dataclass


@dataclass
class RewriteResult:
    original_text: str
    rewritten_text: str
    changes_made: List[Dict[str, str]]
    compliance_improvement: str
    new_risk_estimate: str


@dataclass
class LLMAnalysisResult:
    summary: str
    violations_found: List[Dict[str, str]]
    risk_assessment: str
    recommendations: List[str]


class LLMRewriter:
    def __init__(self, api_key=None, mock_mode=False):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY", "")
        self.mock_mode = mock_mode or not self.api_key
        self.model = "gpt-4"
        if not self.mock_mode:
            try:
                import openai
                self.client = openai.OpenAI(api_key=self.api_key)
            except ImportError:
                self.mock_mode = True

    def analyze_compliance(self, text: str) -> LLMAnalysisResult:
        if self.mock_mode:
            return self._mock_analyze(text)
        try:
            prompt = f'Analyze for SEC/FINRA compliance. Return JSON with summary, violations_found, risk_assessment, recommendations.\n\nText: "{text}"'
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "system", "content": "Compliance expert. JSON only."}, {"role": "user", "content": prompt}],
                temperature=0.2, max_tokens=1500
            )
            data = json.loads(resp.choices[0].message.content)
            return LLMAnalysisResult(data.get("summary", ""), data.get("violations_found", []), data.get("risk_assessment", ""), data.get("recommendations", []))
        except Exception:
            return self._mock_analyze(text)

    def rewrite_compliant(self, text: str, violations: List[Dict], tone="balanced", regulation="SEC") -> RewriteResult:
        if self.mock_mode:
            return self._mock_rewrite(text, violations, tone)
        try:
            vstr = "\n".join([f"- {v.get('rule_name', '')}: \"{v.get('flagged_text', '')}\"" for v in violations])
            prompt = f'Rewrite for {regulation} compliance ({tone} tone). JSON: rewritten_text, changes_made, compliance_improvement, new_risk_estimate.\n\nText: "{text}"\nViolations:\n{vstr}'
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "system", "content": "Compliance writer. JSON only."}, {"role": "user", "content": prompt}],
                temperature=0.3, max_tokens=2000
            )
            data = json.loads(resp.choices[0].message.content)
            return RewriteResult(text, data.get("rewritten_text", text), data.get("changes_made", []), data.get("compliance_improvement", ""), data.get("new_risk_estimate", "GREEN"))
        except Exception:
            return self._mock_rewrite(text, violations)

    def _mock_analyze(self, text):
        tl = text.lower()
        v, r = [], []
        if any(w in tl for w in ["guaranteed", "guarantee", "assured"]):
            v.append({"issue": "Performance guarantee language", "severity": "high", "regulation": "SEC Rule 156", "explanation": "Returns cannot be guaranteed."})
            r.append("Remove guarantee language.")
        if any(w in tl for w in ["risk-free", "risk free", "no risk", "zero risk"]):
            v.append({"issue": "Risk-free claims", "severity": "high", "regulation": "FINRA Rule 2210(d)(1)", "explanation": "All investments carry risk."})
            r.append("Replace risk-free claims.")
        if any(w in tl for w in ["act now", "limited time", "hurry", "don't miss", "do not miss"]):
            v.append({"issue": "Pressure tactics", "severity": "medium", "regulation": "FINRA Rule 2210(d)(1)(A)", "explanation": "Urgency language pressures investors."})
            r.append("Remove urgency language.")
        if any(w in tl for w in ["double", "triple", "multiply"]):
            v.append({"issue": "Exaggerated returns", "severity": "high", "regulation": "SEC Rule 482", "explanation": "Unsubstantiated return promises prohibited."})
            r.append("Replace with factual data.")
        if not any(p in tl for p in ["past performance", "subject to", "may lose", "risk of loss"]):
            if any(w in tl for w in ["return", "profit", "gain", "growth", "earn"]):
                v.append({"issue": "Missing disclosures", "severity": "medium", "regulation": "SEC Rule 482", "explanation": "Performance content needs disclaimers."})
                r.append("Add performance disclaimers.")
        lvl = "HIGH" if len(v) >= 3 else "MODERATE" if v else "LOW"
        return LLMAnalysisResult(
            f"Found {len(v)} compliance issue(s). Risk: {lvl}.", v,
            f"{lvl} risk.", r or ["Content appears compliant."]
        )

    def _mock_rewrite(self, text, violations, tone="balanced"):
    """
    Mock rewrite with tone-specific styles.
    - conservative: Formal, cautious language with strong disclaimers
    - balanced: Professional, neutral language (default)
    - marketing-friendly: Engaging but compliant language
    """
    rw = text
    changes = []

    # Tone-specific replacements
    tone_replacements = {
        "conservative": {
            r"\bguaranteed?\s+(high\s+)?returns?\b": (
                "returns that are subject to significant market risk and uncertainty",
                "Removed guarantee per SEC Rule 156 - conservative tone applied"
            ),
            r"\bguaranteed?\s+(high\s+)?profits?\b": (
                "profits that depend entirely on market conditions",
                "Removed guarantee per SEC Rule 156 - conservative tone applied"
            ),
            r"\brisk[- ]free\b": (
                "carrying inherent investment risks",
                "Replaced risk-free per FINRA Rule 2210 - conservative tone"
            ),
            r"\b(no|zero)\s+risk\b": (
                "significant market risk",
                "Replaced no-risk claim - conservative tone"
            ),
            r"\bact\s+now\b": (
                "please carefully review after thorough due diligence",
                "Removed pressure language - conservative tone"
            ),
            r"\blimited\s+time\s+offer\b": (
                "current investment consideration",
                "Removed urgency - conservative tone"
            ),
            r"\bhurry\b": (
                "we recommend careful evaluation over time",
                "Removed pressure language - conservative tone"
            ),
            r"\bdon't\s+miss\s+out\b": (
                "please review the detailed prospectus",
                "Removed FOMO language - conservative tone"
            ),
            r"\bdo\s+not\s+miss\s+out\b": (
                "please review the detailed prospectus",
                "Removed FOMO language - conservative tone"
            ),
            r"\bdouble\s+your\s+money\b": (
                "potential for capital appreciation over the long term",
                "Removed exaggerated claim - conservative tone"
            ),
            r"\btriple\s+your\s+(money|investment)\b": (
                "potential for long-term capital growth",
                "Removed exaggerated claim - conservative tone"
            ),
            r"\bnever\s+lose\b": (
                "capital preservation is prioritized, though losses are possible",
                "Removed loss prevention claim - conservative tone"
            ),
            r"\bcannot\s+lose\b": (
                "employs risk management, though losses may occur",
                "Removed loss claim - conservative tone"
            ),
            r"\bcan't\s+lose\b": (
                "employs risk management, though losses may occur",
                "Removed loss claim - conservative tone"
            ),
            r"\bsafe\s+investment\b": (
                "investment with defined risk parameters",
                "Replaced safety claim - conservative tone"
            ),
            r"\binsider\s+(information|tip)\b": (
                "publicly available market research",
                "Removed insider reference - conservative tone"
            ),
            r"\bonce\s+in\s+a\s+lifetime\b": (
                "notable but subject to market variability",
                "Removed exaggerated urgency - conservative tone"
            ),
            r"\bexclusive\s+opportunity\b": (
                "investment opportunity subject to detailed disclosures",
                "Removed exclusivity pressure - conservative tone"
            ),
            r"\bperfect\s+for\s+everyone\b": (
                "may be appropriate for qualified investors after careful evaluation",
                "Fixed blanket suitability - conservative tone"
            ),
        },
        "balanced": {
            r"\bguaranteed?\s+(high\s+)?returns?\b": (
                "potential long-term returns subject to market conditions",
                "Removed guarantee per SEC Rule 156 - balanced tone"
            ),
            r"\bguaranteed?\s+(high\s+)?profits?\b": (
                "potential profits subject to market conditions",
                "Removed guarantee per SEC Rule 156 - balanced tone"
            ),
            r"\brisk[- ]free\b": (
                "risk-managed",
                "Replaced risk-free per FINRA Rule 2210 - balanced tone"
            ),
            r"\b(no|zero)\s+risk\b": (
                "managed risk",
                "Replaced no-risk claim - balanced tone"
            ),
            r"\bact\s+now\b": (
                "consider this opportunity",
                "Removed pressure language - balanced tone"
            ),
            r"\blimited\s+time\s+offer\b": (
                "current offering",
                "Removed urgency - balanced tone"
            ),
            r"\bhurry\b": (
                "we encourage you to review",
                "Removed pressure language - balanced tone"
            ),
            r"\bdon't\s+miss\s+out\b": (
                "we invite you to learn more",
                "Removed FOMO language - balanced tone"
            ),
            r"\bdo\s+not\s+miss\s+out\b": (
                "we invite you to learn more",
                "Removed FOMO language - balanced tone"
            ),
            r"\bdouble\s+your\s+money\b": (
                "potential for growth over time",
                "Removed exaggerated claim - balanced tone"
            ),
            r"\btriple\s+your\s+(money|investment)\b": (
                "possibility of meaningful returns",
                "Removed exaggerated claim - balanced tone"
            ),
            r"\bnever\s+lose\b": (
                "seek to preserve capital",
                "Removed loss prevention claim - balanced tone"
            ),
            r"\bcannot\s+lose\b": (
                "designed with risk management in mind",
                "Removed loss claim - balanced tone"
            ),
            r"\bcan't\s+lose\b": (
                "designed with risk management in mind",
                "Removed loss claim - balanced tone"
            ),
            r"\bsafe\s+investment\b": (
                "investment with risk management focus",
                "Replaced safety claim - balanced tone"
            ),
            r"\binsider\s+(information|tip)\b": (
                "thorough market research",
                "Removed insider reference - balanced tone"
            ),
            r"\bonce\s+in\s+a\s+lifetime\b": (
                "noteworthy",
                "Removed exaggerated urgency - balanced tone"
            ),
            r"\bexclusive\s+opportunity\b": (
                "investment opportunity",
                "Removed exclusivity pressure - balanced tone"
            ),
            r"\bperfect\s+for\s+everyone\b": (
                "may be suitable for certain profiles",
                "Fixed blanket suitability - balanced tone"
            ),
        },
        "marketing-friendly": {
            r"\bguaranteed?\s+(high\s+)?returns?\b": (
                "strong return potential in favorable market conditions",
                "Removed guarantee per SEC Rule 156 - marketing tone applied"
            ),
            r"\bguaranteed?\s+(high\s+)?profits?\b": (
                "compelling profit potential based on market performance",
                "Removed guarantee per SEC Rule 156 - marketing tone"
            ),
            r"\brisk[- ]free\b": (
                "thoughtfully risk-managed",
                "Replaced risk-free - marketing tone"
            ),
            r"\b(no|zero)\s+risk\b": (
                "strategically managed risk",
                "Replaced no-risk claim - marketing tone"
            ),
            r"\bact\s+now\b": (
                "explore this exciting opportunity",
                "Removed pressure language - marketing tone"
            ),
            r"\blimited\s+time\s+offer\b": (
                "current investment opportunity",
                "Removed urgency - marketing tone"
            ),
            r"\bhurry\b": (
                "discover more about our strategy",
                "Removed pressure language - marketing tone"
            ),
            r"\bdon't\s+miss\s+out\b": (
                "explore what this could mean for your portfolio",
                "Removed FOMO language - marketing tone"
            ),
            r"\bdo\s+not\s+miss\s+out\b": (
                "explore what this could mean for your portfolio",
                "Removed FOMO language - marketing tone"
            ),
            r"\bdouble\s+your\s+money\b": (
                "aim for meaningful long-term wealth growth",
                "Removed exaggerated claim - marketing tone"
            ),
            r"\btriple\s+your\s+(money|investment)\b": (
                "target strong long-term investment growth",
                "Removed exaggerated claim - marketing tone"
            ),
            r"\bnever\s+lose\b": (
                "prioritize capital preservation",
                "Removed loss prevention claim - marketing tone"
            ),
            r"\bcannot\s+lose\b": (
                "designed with robust risk management",
                "Removed loss claim - marketing tone"
            ),
            r"\bcan't\s+lose\b": (
                "designed with robust risk management",
                "Removed loss claim - marketing tone"
            ),
            r"\bsafe\s+investment\b": (
                "well-structured investment approach",
                "Replaced safety claim - marketing tone"
            ),
            r"\binsider\s+(information|tip)\b": (
                "in-depth market analysis",
                "Removed insider reference - marketing tone"
            ),
            r"\bonce\s+in\s+a\s+lifetime\b": (
                "distinctive",
                "Removed exaggerated urgency - marketing tone"
            ),
            r"\bexclusive\s+opportunity\b": (
                "special investment offering",
                "Removed exclusivity pressure - marketing tone"
            ),
            r"\bperfect\s+for\s+everyone\b": (
                "designed for a range of investor profiles",
                "Fixed blanket suitability - marketing tone"
            ),
        },
    }

    # Select the correct tone map (fallback to balanced)
    replacements = tone_replacements.get(tone, tone_replacements["balanced"])

    # Apply replacements
    for pat, (repl, reason) in replacements.items():
        m = re.search(pat, rw, re.IGNORECASE)
        if m:
            changes.append({
                "original": m.group(),
                "replacement": repl,
                "reason": reason
            })
            rw = re.sub(pat, repl, rw, count=1, flags=re.IGNORECASE)

    # Add appropriate disclosure based on tone
    if changes and "past performance" not in rw.lower():
        if tone == "conservative":
            disc = "\n\nImportant Disclosure: Past performance is not indicative of future results. All investments carry substantial risk, including the potential loss of principal. This information is for educational purposes only and should not be construed as investment advice. Please consult a qualified financial advisor before making any investment decisions."
        elif tone == "marketing-friendly":
            disc = "\n\nDisclosure: Past performance doesn't guarantee future results. All investments involve risk, including possible loss of principal. Please consult your financial advisor to determine if this opportunity aligns with your goals."
        else:  # balanced
            disc = "\n\nDisclosure: Past performance is not indicative of future results. All investments involve risk, including the potential loss of principal."

        rw += disc
        changes.append({
            "original": "[No disclosure present]",
            "replacement": f"Added compliance disclosure ({tone} style)",
            "reason": f"SEC Rule 482 - {tone} tone disclosure applied"
        })

    # Build improvement summary with tone context
    tone_description = {
        "conservative": "Applied conservative tone with formal language and strong risk emphasis.",
        "balanced": "Applied balanced tone with professional, neutral language.",
        "marketing-friendly": "Applied marketing-friendly tone while maintaining full compliance."
    }

    imp = f"Made {len(changes)} improvement(s). " if changes else "No changes needed. "
    imp += tone_description.get(tone, "Compliance enhanced.")

    return RewriteResult(text, rw.strip(), changes, imp, "GREEN")
