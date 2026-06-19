/**
 * AnalysisView - Shows violations with severity badges and explanations
 */
import React from "react";
import {
  Paper, Typography, Box, Chip, Accordion, AccordionSummary,
  AccordionDetails, Alert, Divider
} from "@mui/material";
import ExpandMoreIcon from "@mui/icons-material/ExpandMore";

const SEVERITY_COLORS = { high: "error", medium: "warning", low: "info" };

export default function AnalysisView({ analysis }) {
  if (!analysis) return null;

  return (
    <Paper elevation={3} sx={{ p: 3, mb: 3 }}>
      <Typography variant="h6" gutterBottom>
        Analysis Results - {analysis.total_violations} Violation(s) Found
      </Typography>

      <Alert severity={analysis.total_violations > 2 ? "error" : analysis.total_violations > 0 ? "warning" : "success"} sx={{ mb: 2 }}>
        {analysis.summary}
      </Alert>

      {analysis.flagged_phrases?.length > 0 && (
        <Box sx={{ mb: 2 }}>
          <Typography variant="subtitle2">Flagged Phrases:</Typography>
          <Box sx={{ display: "flex", gap: 0.5, flexWrap: "wrap", mt: 0.5 }}>
            {analysis.flagged_phrases.map((phrase, i) => (
              <Chip key={i} label={`"${phrase}"`} color="error" size="small" variant="outlined" />
            ))}
          </Box>
        </Box>
      )}

      <Divider sx={{ my: 2 }} />

      {analysis.violations?.map((v, idx) => (
        <Accordion key={idx} sx={{ mb: 1 }}>
          <AccordionSummary expandIcon={<ExpandMoreIcon />}>
            <Box sx={{ display: "flex", alignItems: "center", gap: 1, width: "100%" }}>
              <Chip label={v.severity.toUpperCase()} color={SEVERITY_COLORS[v.severity]} size="small" />
              <Typography variant="subtitle2">{v.rule_name}</Typography>
              <Chip label={v.rule_id} size="small" variant="outlined" sx={{ ml: "auto" }} />
            </Box>
          </AccordionSummary>
          <AccordionDetails>
            <Typography variant="body2" sx={{ mb: 1 }}>
              <strong>Flagged Text:</strong>{" "}
              <span style={{ backgroundColor: "#ffcdd2", padding: "2px 6px", borderRadius: 4 }}>
                "{v.flagged_text}"
              </span>
            </Typography>
            <Typography variant="body2" sx={{ mb: 1 }}>
              <strong>Regulation:</strong> {v.regulation}
            </Typography>
            <Typography variant="body2" sx={{ mb: 1 }}>
              <strong>Explanation:</strong> {v.explanation}
            </Typography>
            {v.suggested_fix && (
              <Alert severity="info" sx={{ mt: 1 }}>
                <strong>Suggested Fix:</strong> {v.suggested_fix}
              </Alert>
            )}
          </AccordionDetails>
        </Accordion>
      ))}

      {analysis.entities?.length > 0 && (
        <Box sx={{ mt: 2 }}>
          <Typography variant="subtitle2">Detected Entities:</Typography>
          <Box sx={{ display: "flex", gap: 0.5, flexWrap: "wrap", mt: 0.5 }}>
            {analysis.entities.map((e, i) => (
              <Chip key={i} label={`${e.text} (${e.label})`} size="small" color="default" variant="outlined" />
            ))}
          </Box>
        </Box>
      )}
    </Paper>
  );
}