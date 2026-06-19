/**
 * UploadPanel - Document upload with text area and drag-drop
 */
import React, { useState } from "react";
import {
  Box, Button, TextField, Typography, Paper, Chip,
  FormControl, InputLabel, Select, MenuItem, CircularProgress
} from "@mui/material";
import CloudUploadIcon from "@mui/icons-material/CloudUpload";
import PlayArrowIcon from "@mui/icons-material/PlayArrow";

const SAMPLE_TEXTS = {
  "Advisor Email (Violations)":
    "Dear Client, I am excited to share this exclusive opportunity with you! Our new fund offers guaranteed high returns with zero risk. Act now before this limited time offer expires! You will earn at least 15% annually - this is a safe investment that cannot lose. Do not miss out on this once in a lifetime chance to double your money!",
  "Marketing Brochure (Violations)":
    "Welcome to Elite Growth Fund - your path to risk-free wealth! Our fund has always outperformed the market and delivered guaranteed profits to our investors. Our best quarter saw 45% returns. This is perfect for everyone - invest with us today and watch your money multiply! No fees, no hidden charges. Based on insider knowledge of market trends.",
  "Compliant Advisory":
    "We are pleased to present our Balanced Growth Portfolio, designed to pursue competitive long-term returns while managing risk exposure. Past performance is not indicative of future results. All investments involve risk, including the potential loss of principal. Returns will vary based on market conditions. Please review the prospectus carefully before investing and consult your financial advisor.",
};

export default function UploadPanel({ onAnalyze, loading }) {
  const [text, setText] = useState("");
  const [docType, setDocType] = useState("email");

  const handleSampleLoad = (sampleName) => {
    setText(SAMPLE_TEXTS[sampleName]);
  };

  return (
    <Paper elevation={3} sx={{ p: 3, mb: 3 }}>
      <Typography variant="h6" gutterBottom>
        Content Upload
      </Typography>

      {/* Sample Text Buttons */}
      <Box sx={{ mb: 2 }}>
        <Typography variant="caption" color="text.secondary">
          Load sample text:
        </Typography>
        <Box sx={{ display: "flex", gap: 1, mt: 0.5, flexWrap: "wrap" }}>
          {Object.keys(SAMPLE_TEXTS).map((name) => (
            <Chip
              key={name}
              label={name}
              onClick={() => handleSampleLoad(name)}
              color={name.includes("Compliant") ? "success" : "warning"}
              variant="outlined"
              size="small"
              clickable
            />
          ))}
        </Box>
      </Box>

      {/* Document Type */}
      <FormControl size="small" sx={{ mb: 2, minWidth: 200 }}>
        <InputLabel>Document Type</InputLabel>
        <Select value={docType} label="Document Type" onChange={(e) => setDocType(e.target.value)}>
          <MenuItem value="email">Email</MenuItem>
          <MenuItem value="chat">Chat Transcript</MenuItem>
          <MenuItem value="marketing">Marketing Material</MenuItem>
          <MenuItem value="advisory">Advisory Communication</MenuItem>
          <MenuItem value="report">Report</MenuItem>
        </Select>
      </FormControl>

      {/* Text Area */}
      <TextField
        fullWidth
        multiline
        rows={8}
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder="Paste advisor email, marketing content, or financial communication here..."
        variant="outlined"
        sx={{ mb: 2 }}
      />

      {/* Analyze Button */}
      <Box sx={{ display: "flex", gap: 2, alignItems: "center" }}>
        <Button
          variant="contained"
          color="primary"
          size="large"
          startIcon={loading ? <CircularProgress size={20} color="inherit" /> : <PlayArrowIcon />}
          onClick={() => onAnalyze(text, docType)}
          disabled={text.length < 10 || loading}
        >
          {loading ? "Analyzing..." : "Analyze Compliance"}
        </Button>
        <Typography variant="caption" color="text.secondary">
          {text.length} characters | {text.split(/\s+/).filter(Boolean).length} words
        </Typography>
      </Box>
    </Paper>
  );
}