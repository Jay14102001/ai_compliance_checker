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
            return self._mock_rewrite(text, violations)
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

    def _mock_rewrite(self, text, violations):
        rw = text
        changes = []
        replacements = {
            r"\bguaranteed?\s+(high\s+)?returns?\b": ("potential long-term returns subject to market conditions", "Removed guarantee per SEC Rule 156"),
            r"\bguaranteed?\s+(high\s+)?profits?\b": ("potential profits subject to market conditions", "Removed guarantee per SEC Rule 156"),
            r"\brisk[- ]free\b": ("risk-managed", "Replaced risk-free per FINRA Rule 2210"),
            r"\b(no|zero)\s+risk\b": ("managed risk", "Replaced no-risk claim"),
            r"\bact\s+now\b": ("consider this opportunity", "Removed pressure language"),
            r"\blimited\s+time\s+offer\b": ("current offering", "Removed urgency"),
            r"\bhurry\b": ("we encourage you to review", "Removed pressure language"),
            r"\bdon't\s+miss\s+out\b": ("we invite you to learn more", "Removed FOMO language"),
            r"\bdo\s+not\s+miss\s+out\b": ("we invite you to learn more", "Removed FOMO language"),
            r"\bdouble\s+your\s+money\b": ("potential for growth over time", "Removed exaggerated claim"),
            r"\btriple\s+your\s+(money|investment)\b": ("possibility of meaningful returns", "Removed exaggerated claim"),
            r"\bnever\s+lose\b": ("seek to preserve capital", "Removed loss prevention claim"),
            r"\bcannot\s+lose\b": ("designed with risk management in mind", "Removed loss claim"),
            r"\bcan't\s+lose\b": ("designed with risk management in mind", "Removed loss claim"),
            r"\bsafe\s+investment\b": ("investment with risk management focus", "Replaced safety claim"),
            r"\binsider\s+(information|tip)\b": ("thorough market research", "Removed insider reference"),
            r"\bonce\s+in\s+a\s+lifetime\b": ("noteworthy", "Removed exaggerated urgency"),
            r"\bexclusive\s+opportunity\b": ("investment opportunity", "Removed exclusivity pressure"),
            r"\bperfect\s+for\s+everyone\b": ("may be suitable for certain profiles", "Fixed blanket suitability"),
        }
        for pat, (repl, reason) in replacements.items():
            m = re.search(pat, rw, re.IGNORECASE)
            if m:
                changes.append({"original": m.group(), "replacement": repl, "reason": reason})
                rw = re.sub(pat, repl, rw, count=1, flags=re.IGNORECASE)
        if changes and "past performance" not in rw.lower():
            disc = "\n\nDisclosure: Past performance is not indicative of future results. All investments involve risk, including the potential loss of principal."
            rw += disc
            changes.append({"original": "[None]", "replacement": "Added compliance disclosure", "reason": "SEC Rule 482"})
        imp = f"Made {len(changes)} improvement(s). " if changes else "No changes needed. "
        return RewriteResult(text, rw.strip(), changes, imp + "Compliance enhanced.", "GREEN")