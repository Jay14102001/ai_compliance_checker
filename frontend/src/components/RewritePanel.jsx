/**
 * RewritePanel - Side-by-side original vs rewritten text with tone selection
 * FIXED: Handles multiple rewrites with different tones properly
 */
import React, { useState, useEffect } from "react";
import {
  Paper, Typography, Box, Button, Grid, Alert, Chip,
  FormControl, InputLabel, Select, MenuItem, CircularProgress,
  List, ListItem, ListItemText
} from "@mui/material";
import AutoFixHighIcon from "@mui/icons-material/AutoFixHigh";
import RefreshIcon from "@mui/icons-material/Refresh";

export default function RewritePanel({
  originalText,
  violations,
  onRewrite,
  rewriteResult,
  loading
}) {
  const [tone, setTone] = useState("balanced");
  const [lastAppliedTone, setLastAppliedTone] = useState(null);

  // Reset lastAppliedTone when original text changes (new analysis)
  useEffect(() => {
    setLastAppliedTone(null);
  }, [originalText]);

  if (!originalText || !violations?.length) return null;

  const handleRewriteClick = () => {
    setLastAppliedTone(tone);
    onRewrite(tone);
  };

  const toneChanged = lastAppliedTone !== null && lastAppliedTone !== tone;

  const toneColors = {
    conservative: "#1a237e",
    balanced: "#7c4dff",
    "marketing-friendly": "#00bcd4"
  };

  const toneDescriptions = {
    conservative: "Formal, cautious language with strong risk emphasis",
    balanced: "Professional, neutral tone (recommended)",
    "marketing-friendly": "Engaging while remaining fully compliant"
  };

  return (
    <Paper elevation={3} sx={{ p: 3, mb: 3 }}>
      {/* Header */}
      <Box sx={{
        display: "flex",
        alignItems: "center",
        justifyContent: "space-between",
        mb: 2,
        flexWrap: "wrap",
        gap: 2
      }}>
        <Typography variant="h6">Smart Compliant Rewrite</Typography>

        <Box sx={{ display: "flex", gap: 1, alignItems: "center" }}>
          <FormControl size="small" sx={{ minWidth: 180 }}>
            <InputLabel>Tone</InputLabel>
            <Select
              value={tone}
              label="Tone"
              onChange={(e) => setTone(e.target.value)}
              disabled={loading}
            >
              <MenuItem value="conservative">Conservative</MenuItem>
              <MenuItem value="balanced">Balanced</MenuItem>
              <MenuItem value="marketing-friendly">Marketing-Friendly</MenuItem>
            </Select>
          </FormControl>

          <Button
            variant="contained"
            color="secondary"
            startIcon={
              loading ? (
                <CircularProgress size={20} color="inherit" />
              ) : rewriteResult ? (
                <RefreshIcon />
              ) : (
                <AutoFixHighIcon />
              )
            }
            onClick={handleRewriteClick}
            disabled={loading}
            sx={{
              bgcolor: toneColors[tone],
              "&:hover": {
                bgcolor: toneColors[tone],
                opacity: 0.9
              }
            }}
          >
            {loading
              ? "Rewriting..."
              : rewriteResult
              ? `Re-Fix with ${tone.charAt(0).toUpperCase() + tone.slice(1)} Tone`
              : "Fix with AI"}
          </Button>
        </Box>
      </Box>

      {/* Tone description */}
      <Alert
        severity="info"
        sx={{ mb: 2 }}
        icon={false}
      >
        <strong>Selected Tone: {tone.charAt(0).toUpperCase() + tone.slice(1)}</strong> — {toneDescriptions[tone]}
      </Alert>

      {/* Warning when tone changed but not applied */}
      {toneChanged && rewriteResult && (
        <Alert severity="warning" sx={{ mb: 2 }}>
          You changed the tone to <strong>{tone}</strong>. Click the button above to apply the new tone.
        </Alert>
      )}

      {/* Results */}
      {rewriteResult && (
        <>
          {/* Current applied tone indicator */}
          {lastAppliedTone && (
            <Box sx={{ mb: 2 }}>
              <Chip
                label={`Applied Tone: ${lastAppliedTone.charAt(0).toUpperCase() + lastAppliedTone.slice(1)}`}
                sx={{
                  bgcolor: toneColors[lastAppliedTone],
                  color: "white",
                  fontWeight: "bold"
                }}
              />
            </Box>
          )}

          <Grid container spacing={2}>
            <Grid item xs={12} md={6}>
              <Typography variant="subtitle2" color="error" gutterBottom>
                ❌ Original (Non-Compliant)
              </Typography>
              <Box sx={{
                p: 2,
                bgcolor: "#ffebee",
                borderRadius: 1,
                fontSize: 14,
                minHeight: 150,
                border: "1px solid #ef9a9a"
              }}>
                {rewriteResult.original_text}
              </Box>
            </Grid>
            <Grid item xs={12} md={6}>
              <Typography variant="subtitle2" color="success.main" gutterBottom>
                ✅ Rewritten (Compliant)
              </Typography>
              <Box sx={{
                p: 2,
                bgcolor: "#e8f5e9",
                borderRadius: 1,
                fontSize: 14,
                minHeight: 150,
                border: "1px solid #a5d6a7",
                whiteSpace: "pre-wrap"
              }}>
                {rewriteResult.rewritten_text}
              </Box>
            </Grid>
          </Grid>

          {/* Changes list */}
          <Box sx={{ mt: 2 }}>
            <Typography variant="subtitle2" gutterBottom>
              Changes Applied ({rewriteResult.changes_made?.length || 0}):
            </Typography>
            <List dense>
              {rewriteResult.changes_made?.map((c, i) => (
                <ListItem key={`${lastAppliedTone}-${i}`} sx={{ pl: 0 }}>
                  <ListItemText
                    primary={
                      <Box sx={{ display: "flex", alignItems: "center", flexWrap: "wrap", gap: 1 }}>
                        <Chip
                          label={c.original}
                          size="small"
                          color="error"
                          variant="outlined"
                        />
                        <Typography variant="body2">→</Typography>
                        <Chip
                          label={c.replacement}
                          size="small"
                          color="success"
                          variant="outlined"
                        />
                      </Box>
                    }
                    secondary={c.reason}
                  />
                </ListItem>
              ))}
            </List>
          </Box>

          <Alert severity="success" sx={{ mt: 2 }}>
            <strong>{rewriteResult.compliance_improvement}</strong>
            <br />
            Estimated new risk level: <strong>{rewriteResult.new_risk_estimate}</strong>
          </Alert>
        </>
      )}
    </Paper>
  );
}
