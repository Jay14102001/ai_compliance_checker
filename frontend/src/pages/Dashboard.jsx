/**
 * Dashboard - Main page composing all compliance checker components
 */
import React, { useState } from "react";
import { Container, Typography, Box, AppBar, Toolbar, Alert, Snackbar } from "@mui/material";
import ShieldIcon from "@mui/icons-material/Shield";
import UploadPanel from "../components/UploadPanel";
import RiskScoreCard from "../components/RiskScoreCard";
import AnalysisView from "../components/AnalysisView";
import RewritePanel from "../components/RewritePanel";
import AuditTrail from "../components/AuditTrail";
import { analyzeText, rewriteText, getAuditTrail } from "../services/api";

export default function Dashboard() {
  const [analysis, setAnalysis] = useState(null);
  const [rewriteResult, setRewriteResult] = useState(null);
  const [auditData, setAuditData] = useState(null);
  const [originalText, setOriginalText] = useState("");
  const [loading, setLoading] = useState(false);
  const [rewriteLoading, setRewriteLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleAnalyze = async (text, docType) => {
    setLoading(true);
    setError(null);
    setRewriteResult(null);
    setOriginalText(text);
    try {
      const response = await analyzeText(text, "dashboard", docType);
      setAnalysis(response.data);
      if (response.data.document_id) {
        const auditRes = await getAuditTrail(response.data.document_id);
        setAuditData(auditRes.data);
      }
    } catch (err) {
      setError(err.response?.data?.detail || "Analysis failed. Is the backend running?");
    }
    setLoading(false);
  };

  const handleRewrite = async (tone) => {
    if (!analysis?.violations?.length) return;

    // Force clear the previous result to trigger re-render
    setRewriteResult(null);
    setRewriteLoading(true);

    try {
      const response = await rewriteText(originalText, analysis.violations, tone);

      // Add timestamp to force React to detect state change
      setRewriteResult({
        ...response.data,
        _timestamp: Date.now(),
        _appliedTone: tone
      });
    } catch (err) {
      setError(err.response?.data?.detail || "Rewrite failed.");
    } finally {
      setRewriteLoading(false);
    }
  };

  return (
    <Box>
      <AppBar position="static" sx={{ bgcolor: "#1a237e" }}>
        <Toolbar>
          <ShieldIcon sx={{ mr: 1 }} />
          <Typography variant="h6" sx={{ flexGrow: 1 }}>
            AI Compliance Checker
          </Typography>
          <Typography variant="caption">TfO AI Hackathon 2026</Typography>
        </Toolbar>
      </AppBar>

      <Container maxWidth="lg" sx={{ mt: 3, mb: 5 }}>
        <UploadPanel onAnalyze={handleAnalyze} loading={loading} />
        {analysis && <RiskScoreCard riskScore={analysis.risk_score} />}
        {analysis && <AnalysisView analysis={analysis} />}
        {analysis?.violations?.length > 0 && (
          <RewritePanel
            originalText={originalText}
            violations={analysis.violations}
            onRewrite={handleRewrite}
            rewriteResult={rewriteResult}
            loading={rewriteLoading}
          />
        )}
        {auditData && <AuditTrail auditData={auditData} />}
      </Container>

      <Snackbar open={!!error} autoHideDuration={6000} onClose={() => setError(null)}>
        <Alert severity="error" onClose={() => setError(null)}>{error}</Alert>
      </Snackbar>
    </Box>
  );
}
