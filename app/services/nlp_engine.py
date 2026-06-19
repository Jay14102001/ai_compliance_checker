import re
from typing import List
from dataclasses import dataclass, field


@dataclass
class Entity:
    text: str
    label: str
    start: int
    end: int


@dataclass
class RiskyPhrase:
    phrase: str
    category: str
    start: int
    end: int
    severity: str


@dataclass
class NLPResult:
    entities: List[Entity] = field(default_factory=list)
    risky_phrases: List[RiskyPhrase] = field(default_factory=list)
    categories: List[str] = field(default_factory=list)
    financial_claims: List[str] = field(default_factory=list)
    word_count: int = 0
    sentence_count: int = 0


class NLPEngine:
    def __init__(self):
        self.entity_patterns = {
            "MONEY": r"\$[\d,]+(?:\.\d{2})?|(?:USD|EUR|GBP|INR)\s*[\d,]+(?:\.\d{2})?",
            "PERCENTAGE": r"\d+(?:\.\d+)?\s*(?:%|percent|basis points|bps)",
            "FINANCIAL_PRODUCT": r"\b(?:mutual fund|ETF|bond|stock|equity|derivative|option|futures|annuity|IRA|401k|Roth|CD|treasury|money market|hedge fund|index fund|REIT|securities)s?\b",
            "ORGANIZATION": r"\b(?:SEC|FINRA|FDIC|SIPC|NYSE|NASDAQ|Federal Reserve|CFTC|OCC)\b",
            "TIME_PERIOD": r"\b(?:\d+[- ](?:year|month|week|day|quarter)s?|annually|quarterly|monthly|YTD|year-to-date)\b",
        }
        self.risky_patterns = {
            "guaranteed_returns": {
                "patterns": [
                    r"\bguarantee[ds]?\s+(?:(?:high|excellent|great|strong)\s+)?(?:return|profit|income|growth|gain|yield)s?\b",
                    r"\bassured\s+(?:return|profit|income)s?\b",
                ],
                "category": "prohibited_claims", "severity": "high"
            },
            "risk_free": {
                "patterns": [
                    r"\b(?:risk[- ]free|riskless|zero\s+risk|no\s+risk|without\s+risk)\b",
                    r"\b(?:completely|100%|totally|absolutely)\s+safe\b",
                    r"\bsafe\s+investment\b",
                ],
                "category": "risk_misrepresentation", "severity": "high"
            },
            "no_loss": {
                "patterns": [
                    r"\b(?:no|zero)\s+loss\b",
                    r"\b(?:never|cannot|can't|won't|will not)\s+lose\b",
                    r"\bno\s+downside\b",
                ],
                "category": "prohibited_claims", "severity": "high"
            },
            "urgency_pressure": {
                "patterns": [
                    r"\b(?:act\s+now|act\s+fast|limited\s+time|don't\s+miss\s+out|do\s+not\s+miss\s+out|last\s+chance|hurry)\b",
                    r"\b(?:once\s+in\s+a\s+lifetime|exclusive\s+opportunity|urgent\s+opportunity)\b",
                    r"\b(?:time\s+is\s+running\s+out|before\s+it's\s+too\s+late)\b",
                ],
                "category": "misleading_language", "severity": "medium"
            },
            "performance_exaggeration": {
                "patterns": [
                    r"\b(?:always|consistently)\s+(?:outperform|beat|profitable)\b",
                    r"\bnever\s+underperform\b",
                    r"\b(?:double|triple|multiply)\s+your\s+(?:money|investment)\b",
                ],
                "category": "performance_claims", "severity": "high"
            },
            "insider_info": {
                "patterns": [
                    r"\b(?:insider|inside|confidential)\s+(?:information|tip|knowledge)\b",
                    r"\bnon[- ]public\s+information\b",
                    r"\bsecret\s+investment\b",
                ],
                "category": "prohibited_claims", "severity": "high"
            },
            "misleading_comparison": {
                "patterns": [
                    r"\bbetter\s+than\s+(?:savings|a\s+bank|banks)\b",
                    r"\b(?:as\s+safe\s+as|safer\s+than)\s+(?:treasuries|stocks|bonds)\b",
                ],
                "category": "misleading_language", "severity": "medium"
            },
            "suitability_blanket": {
                "patterns": [
                    r"\b(?:perfect|suitable|ideal|right)\s+for\s+(?:everyone|all\s+investors|any\s+(?:portfolio|investor))\b",
                    r"\beveryone\s+should\s+invest\b",
                ],
                "category": "misleading_language", "severity": "medium"
            },
        }
        self.claim_patterns = [
            r"\b(?:will|shall|can)\s+(?:earn|generate|produce|deliver|achieve|return|yield|make)\b",
            r"\b(?:expected|projected|anticipated)\s+(?:return|growth|income|yield)s?\b",
            r"\b\d+(?:\.\d+)?%\s+(?:return|growth|yield|interest|dividend)\b",
        ]

    def analyze(self, text: str) -> NLPResult:
        result = NLPResult()
        result.word_count = len(text.split())
        result.sentence_count = len(re.split(r"[.!?]+", text.strip()))
        result.entities = self._extract_entities(text)
        result.risky_phrases = self._detect_risky_phrases(text)
        result.categories = list(set(rp.category for rp in result.risky_phrases))
        result.financial_claims = self._identify_claims(text)
        return result

    def _extract_entities(self, text):
        entities = []
        for label, pattern in self.entity_patterns.items():
            for m in re.finditer(pattern, text, re.IGNORECASE):
                entities.append(Entity(m.group(), label, m.start(), m.end()))
        return entities

    def _detect_risky_phrases(self, text):
        phrases = []
        for gname, gdata in self.risky_patterns.items():
            for pat in gdata["patterns"]:
                for m in re.finditer(pat, text, re.IGNORECASE):
                    phrases.append(RiskyPhrase(m.group(), gdata["category"], m.start(), m.end(), gdata["severity"]))
        return phrases

    def _identify_claims(self, text):
        claims = []
        for pat in self.claim_patterns:
            for m in re.finditer(pat, text, re.IGNORECASE):
                s = max(0, m.start() - 50)
                e = min(len(text), m.end() + 50)
                claims.append(text[s:e].strip())
        return list(set(claims))