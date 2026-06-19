"""
╔══════════════════════════════════════════════════════════════╗
║            AI COMPLIANCE CHECKER - MAIN APP                  ║
║         FastAPI application with CORS & route mounting       ║
╚══════════════════════════════════════════════════════════════╝
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from app.api.routes import router as api_router


# --- Lifespan (startup/shutdown events) ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown logic."""
    # Startup
    print("=" * 60)
    print("🚀 AI Compliance Checker starting up...")
    print("=" * 60)
    print("📋 Services initialized:")
    print("   ✅ NLP Engine (regex-based)")
    print("   ✅ Compliance Rule Engine (16 rules)")
    print("   ✅ Risk Scorer (0-100 composite)")
    print("   ✅ LLM Rewriter (mock mode)")
    print("   ✅ In-memory document store")
    print("=" * 60)
    print("📡 API docs available at: http://localhost:8000/docs")
    print("=" * 60)
    
    yield
    
    # Shutdown
    print("\n🛑 AI Compliance Checker shutting down...")


# --- Create FastAPI App ---
app = FastAPI(
    title="AI Compliance Checker",
    description="""
    🛡️ **AI-Powered Financial Compliance Validation Platform**
    
    Analyzes advisor communications, marketing materials, and financial 
    recommendations to ensure adherence to SEC/FINRA regulations.
    
    **Features:**
    - 📊 Compliance Risk Scoring (0-100 with RED/AMBER/GREEN)
    - 🔍 Real-time NLP Text Analysis
    - ⚖️ SEC/FINRA Rule Engine (16+ rules)
    - ✍️ AI-Powered Compliant Rewrites
    - 📝 Full Audit Trail
    - 💡 Explainable AI Outputs
    
    **Built for TfO AI Hackathon 2026**
    """,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)


# --- CORS Middleware ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For hackathon; restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Mount Routes ---
app.include_router(api_router)


# --- Root Endpoint ---
@app.get("/", tags=["Root"])
async def root():
    """Welcome endpoint with API overview."""
    return {
        "service": "AI Compliance Checker 🛡️",
        "version": "1.0.0",
        "status": "running",
        "hackathon": "TfO AI Hackathon 2026",
        "endpoints": {
            "docs": "/docs",
            "health": "/api/health",
            "analyze": "POST /api/analyze",
            "upload": "POST /api/upload",
            "rewrite": "POST /api/rewrite",
            "score": "GET /api/score/{doc_id}",
            "audit": "GET /api/audit/{doc_id}",
            "rules": "GET /api/rules",
            "documents": "GET /api/documents"
        }
    }