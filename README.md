# AI Compliance Checker

**AI-Powered Financial Compliance Validation Platform**

Built for **TfO AI Hackathon 2026** | Team: Jayasimha Vanam, Bramhendra Achari Vadla

---

## Overview

An AI-driven compliance validation platform that reviews advisor communications, marketing materials, and financial recommendations to ensure adherence to **SEC/FINRA regulations** and company policies.

### What It Detects
- Misleading language
- Prohibited claims (guaranteed returns, risk-free claims)
- Missing disclosures
- Regulatory violations
- Urgency/pressure tactics
- Insider information hints

### Key Features
| Feature | Description |
|---------|-------------|
| **Compliance Risk Scoring** | Composite score (0-100) with RED/AMBER/GREEN classification |
| **Real-time NLP Analysis** | Entity extraction, risky phrase detection, claim identification |
| **SEC/FINRA Rule Engine** | 16+ configurable compliance rules in JSON format |
| **Smart Rewrite** | AI-powered compliant text suggestions (OpenAI GPT) |
| **Audit Trail** | Complete logging of every scan, flag, and rewrite |
| **Explainable AI** | Shows *why* something was flagged with regulation references |

---

## Architecture

```
[Document Input] --> (Email / PDF / Chat / Voice)
        |
        v
[OCR + NLP Pipeline] --> (Regex NER + spaCy + Transformers)
        |
        v
[Compliance Rule Engine] --> (16 SEC/FINRA Rules in JSON)
        |
        v
[LLM Analysis Layer] --> (OpenAI GPT / Mock Mode)
        |
        v
[Risk Dashboard] --> (React.js + Material UI)
```

---

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+ (for frontend)
- (Optional) Docker & Docker Compose

### Option 1: Local Setup

**Backend:**
```bash
cd ai_compliance_checker

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# (Optional) Set OpenAI API key for live LLM mode
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# Start the API server
python run.py
```

The API will be available at: **http://localhost:8000**
Swagger docs at: **http://localhost:8000/docs**

**Frontend:**
```bash
cd frontend

# Install dependencies
npm install

# Start React dev server
npm start
```

The UI will be available at: **http://localhost:3000**

### Option 2: Docker

```bash
docker-compose up --build
```

This starts:
- API at http://localhost:8000
- Frontend at http://localhost:3000
- PostgreSQL at localhost:5432

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/health` | Health check & service status |
| `POST` | `/api/analyze` | Full compliance analysis pipeline |
| `POST` | `/api/upload` | Upload document for analysis |
| `GET` | `/api/score/{doc_id}` | Get risk score for analyzed document |
| `POST` | `/api/rewrite` | AI-powered compliant rewrite |
| `GET` | `/api/audit/{doc_id}` | Get audit trail for a document |
| `GET` | `/api/rules` | List all compliance rules |
| `GET` | `/api/documents` | List all uploaded documents |

### Example: Analyze Text

```bash
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Guaranteed high returns with zero risk! Act now!",
    "source": "test",
    "document_type": "email"
  }'
```

### Example: Rewrite Text

```bash
curl -X POST http://localhost:8000/api/rewrite \
  -H "Content-Type: application/json" \
  -d '{
    "original_text": "Guaranteed high returns with zero risk!",
    "violations": [{"rule_name": "No Guaranteed Returns", "flagged_text": "Guaranteed high returns", "severity": "high"}],
    "tone": "balanced"
  }'
```

---

## Compliance Rules

16 rules covering:

| Category | Examples |
|----------|----------|
| `prohibited_claims` | Guaranteed returns, no loss, unauthorized promises, insider info |
| `risk_misrepresentation` | Risk-free claims, zero risk, safe investment |
| `performance_claims` | Always outperform, cherry-picked performance |
| `misleading_language` | Urgency tactics, misleading comparisons, blanket suitability |
| `missing_disclosure` | Missing risk disclosure, omitting fees, tax disclaimers |

Rules are fully configurable in `app/rules/compliance_rules.json`.

---

## Risk Scoring

| Level | Score Range | Action Required |
|-------|-------------|-----------------|
| **RED** | 70-100 | Immediate legal review required |
| **AMBER** | 40-69 | Compliance review needed |
| **GREEN** | 0-39 | Content appears compliant |

**Scoring Formula:**
```
Composite = Severity_Weighted + Disclosure_Penalty + Volume_Penalty (capped at 100)
```

- Severity weights: High=30, Medium=15, Low=5
- Category multipliers: prohibited_claims=1.5x, risk_misrepresentation=1.3x
- Missing disclosure: +10 per missing disclosure
- Volume penalty: +3 per violation (capped at 20)

---

## Testing

```bash
# Run all tests
python -m pytest tests/ -v

# Run individual test files
python tests/test_nlp_engine.py
python tests/test_rule_engine.py
python tests/test_risk_scorer.py
python tests/test_api.py
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | FastAPI, Python 3.11 |
| **Frontend** | React.js, Material UI |
| **NLP** | Regex NER, spaCy (optional), HuggingFace |
| **AI/LLM** | OpenAI GPT-4 (with mock mode) |
| **Rules Engine** | Custom JSON-based Python engine |
| **Database** | PostgreSQL (Docker) / In-memory (MVP) |
| **Search** | Elasticsearch |
| **Security** | JWT, AES encryption |
| **Deployment** | Docker, Docker Compose |

---

## Project Structure

```
ai_compliance_checker/
|-- app/
|   |-- main.py                  # FastAPI app entry
|   |-- api/routes.py            # API endpoints
|   |-- core/config.py           # Configuration
|   |-- core/database.py         # Database setup
|   |-- models/schemas.py        # Pydantic models
|   |-- models/db_models.py      # SQLAlchemy models
|   |-- services/
|   |   |-- nlp_engine.py        # NLP processing
|   |   |-- rule_engine.py       # Compliance rules
|   |   |-- risk_scorer.py       # Risk scoring
|   |   |-- llm_rewriter.py      # GPT integration
|   |   |-- document_processor.py # Doc parsing
|   |-- rules/
|       |-- compliance_rules.json # 16 SEC/FINRA rules
|-- frontend/
|   |-- src/components/          # React components
|   |-- src/pages/Dashboard.jsx  # Main dashboard
|   |-- src/services/api.js      # Axios API client
|-- tests/                       # Unit & integration tests
|-- requirements.txt
|-- docker-compose.yml
|-- Dockerfile
|-- run.py                       # Entry point
```

---

## Demo Guide

1. Start the backend: `python run.py`
2. Open http://localhost:8000/docs (Swagger UI)
3. Try the `/api/analyze` endpoint with sample non-compliant text
4. View the risk score, violations, and suggested fixes
5. Use `/api/rewrite` to generate a compliant version
6. Check the audit trail via `/api/audit/{doc_id}`

**Demo Story:**
> "An advisor drafts an email saying 'Guaranteed high returns with zero risk'..."
> The system instantly flags 3+ violations, shows a RED risk score of 87/100,
> explains each violation with regulation references, and auto-rewrites to
> a compliant version.

---

## License

Built for TfO AI Hackathon 2026. Internal use only.