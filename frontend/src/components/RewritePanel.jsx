/**
 * RewritePanel - Side-by-side original vs rewritten text
 */
import React, { useState } from "react";
import {
  Paper, Typography, Box, Button, Grid, Alert, Chip,
  FormControl, InputLabel, Select, MenuItem, CircularProgress, List, ListItem, ListItemText
} from "@mui/material";
import AutoFixHighIcon from "@mui/icons-material/AutoFixHigh";

export default function RewritePanel({ originalText, violations, onRewrite, rewriteResult, loading }) {
  const [tone, setTone] = useState("balanced");

  if (!originalText || !violations?.length) return null;

  return (
    <Paper elevation={3} sx={{ p: 3, mb: 3 }}>
      <Box sx={{ display: "flex", alignItems: "center", justifyContent: "space-between", mb: 2 }}>
        <Typography variant="h6">Smart Compliant Rewrite</Typography>
        <Box sx={{ display: "flex", gap: 1 }}>
          <FormControl size="small" sx={{ minWidth: 150 }}>
            <InputLabel>Tone</InputLabel>
            <Select value={tone} label="Tone" onChange={(e) => setTone(e.target.value)}>
              <MenuItem value="conservative">Conservative</MenuItem>
              <MenuItem value="balanced">Balanced</MenuItem>
              <MenuItem value="marketing-friendly">Marketing-Friendly</MenuItem>
            </Select>
          </FormControl>
          <Button variant="contained" color="secondary"
            startIcon={loading ? <CircularProgress size={20} color="inherit" /> : <AutoFixHighIcon />}
            onClick={() => onRewrite(tone)} disabled={loading}>
            {loading ? "Rewriting..." : "Fix with AI"}
          </Button>
        </Box>
      </Box>

      {rewriteResult && (
        <>
          <Grid container spacing={2}>
            <Grid item xs={6}>
              <Typography variant="subtitle2" color="error">Original (Non-Compliant)</Typography>
              <Box sx={{ p: 2, bgcolor: "#ffebee", borderRadius: 1, mt: 1, fontSize: 14 }}>
                {rewriteResult.original_text}
              </Box>
            </Grid>
            <Grid item xs={6}>
              <Typography variant="subtitle2" color="success.main">Rewritten (Compliant)</Typography>
              <Box sx={{ p: 2, bgcolor: "#e8f5e9", borderRadius: 1, mt: 1, fontSize: 14 }}>
                {rewriteResult.rewritten_text}
              </Box>
            </Grid>
          </Grid>

          <Box sx={{ mt: 2 }}>
            <Typography variant="subtitle2">Changes Made:</Typography>
            <List dense>
              {rewriteResult.changes_made?.map((change, i) => (
                <ListItem key={i}>
                  <ListItemText
                    primary={
                      <>
                        <Chip label={change.original} size="small" color="error" sx={{ mr: 1 }} />
                        {" -> "}
                        <Chip label={change.replacement} size="small" color="success" sx={{ ml: 1 }} />
                      </>
                    }
                    secondary={change.reason}
                  />
                </ListItem>
              ))}
            </List>
          </Box>

          <Alert severity="success" sx={{ mt: 1 }}>
            {rewriteResult.compliance_improvement} | Estimated new risk: {rewriteResult.new_risk_estimate}
          </Alert>
        </>
      )}
    </Paper>
  );
}