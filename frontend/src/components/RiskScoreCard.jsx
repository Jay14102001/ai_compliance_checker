/**
 * RiskScoreCard - Displays risk score with color-coded gauge
 */
import React from "react";
import { Box, Typography, Paper, LinearProgress, Chip, Grid } from "@mui/material";
import WarningIcon from "@mui/icons-material/Warning";
import CheckCircleIcon from "@mui/icons-material/CheckCircle";
import ErrorIcon from "@mui/icons-material/Error";

const RISK_CONFIG = {
  RED: { color: "#d32f2f", bgColor: "#ffebee", icon: <ErrorIcon />, label: "HIGH RISK" },
  AMBER: { color: "#ed6c02", bgColor: "#fff3e0", icon: <WarningIcon />, label: "MODERATE RISK" },
  GREEN: { color: "#2e7d32", bgColor: "#e8f5e9", icon: <CheckCircleIcon />, label: "LOW RISK" },
};

export default function RiskScoreCard({ riskScore }) {
  if (!riskScore) return null;
  const config = RISK_CONFIG[riskScore.risk_level] || RISK_CONFIG.GREEN;

  return (
    <Paper elevation={3} sx={{ p: 3, mb: 3, bgcolor: config.bgColor, border: `2px solid ${config.color}` }}>
      <Grid container spacing={3} alignItems="center">
        <Grid item xs={12} md={4} sx={{ textAlign: "center" }}>
          <Box sx={{
            width: 140, height: 140, borderRadius: "50%", border: `6px solid ${config.color}`,
            display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "center",
            mx: "auto", bgcolor: "white"
          }}>
            <Typography variant="h3" sx={{ color: config.color, fontWeight: "bold" }}>
              {Math.round(riskScore.composite_score)}
            </Typography>
            <Typography variant="caption" color="text.secondary">/100</Typography>
          </Box>
          <Chip icon={config.icon} label={config.label}
            sx={{ mt: 1, bgcolor: config.color, color: "white", fontWeight: "bold" }} />
        </Grid>
        <Grid item xs={12} md={8}>
          <Typography variant="h6" gutterBottom>Risk Assessment</Typography>
          <Box sx={{ mb: 1 }}>
            <Typography variant="body2">Severity Score</Typography>
            <LinearProgress variant="determinate" value={Math.min(riskScore.severity_score, 100)}
              sx={{ height: 10, borderRadius: 5, bgcolor: "#e0e0e0",
                "& .MuiLinearProgress-bar": { bgcolor: config.color } }} />
          </Box>
          <Box sx={{ mb: 1 }}>
            <Typography variant="body2">
              Compliance Confidence: {(riskScore.compliance_confidence * 100).toFixed(0)}%
            </Typography>
            <LinearProgress variant="determinate" value={riskScore.compliance_confidence * 100}
              sx={{ height: 10, borderRadius: 5, bgcolor: "#e0e0e0",
                "& .MuiLinearProgress-bar": { bgcolor: "#2e7d32" } }} />
          </Box>
          <Typography variant="body2" sx={{ mt: 1 }}>
            <strong>Legal Risk:</strong> {riskScore.legal_risk_level}
          </Typography>
        </Grid>
      </Grid>
    </Paper>
  );
}