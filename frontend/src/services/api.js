/**
 * ╔══════════════════════════════════════════════════════════════╗
 * ║       AI COMPLIANCE CHECKER - API SERVICE                    ║
 * ║    Axios-based HTTP client for backend communication         ║
 * ╚══════════════════════════════════════════════════════════════╝
 */

import axios from "axios";

const API_BASE = process.env.REACT_APP_API_URL || "https://ai-compliance-checker-6jzq.onrender.com/";

const api = axios.create({
  baseURL: `${API_BASE}/api`,
  headers: { "Content-Type": "application/json" },
  timeout: 30000,
});

// ========================
//   API METHODS
// ========================

/** Health check */
export const healthCheck = () => api.get("/health");

/** Analyze text for compliance violations */
export const analyzeText = (text, source = "manual", docType = "general") =>
  api.post("/analyze", {
    text,
    source,
    document_type: docType,
  });

/** Upload document (text or file) */
export const uploadDocument = (formData) =>
  api.post("/upload", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });

/** Get risk score for a document */
export const getRiskScore = (docId) => api.get(`/score/${docId}`);

/** Rewrite flagged text */
export const rewriteText = (originalText, violations, tone = "balanced") =>
  api.post("/rewrite", {
    original_text: originalText,
    violations,
    tone,
    regulation: "SEC",
  });

/** Get audit trail for a document */
export const getAuditTrail = (docId) => api.get(`/audit/${docId}`);

/** List all compliance rules */
export const listRules = (category = null) =>
  api.get("/rules", { params: category ? { category } : {} });

/** List all documents */
export const listDocuments = () => api.get("/documents");

export default api;
