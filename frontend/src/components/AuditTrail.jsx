/**
 * AuditTrail - Timeline of audit events
 */
import React from "react";
import { Paper, Typography, Box, Chip, Divider } from "@mui/material";
import TimelineIcon from "@mui/icons-material/Timeline";

const ACTION_COLORS = {
  UPLOAD: "primary", ANALYZE: "warning", REWRITE: "secondary", APPROVE: "success", REJECT: "error",
};

export default function AuditTrail({ auditData }) {
  if (!auditData?.audit_logs?.length) return null;

  return (
    <Paper elevation={3} sx={{ p: 3, mb: 3 }}>
      <Typography variant="h6" gutterBottom>
        <TimelineIcon sx={{ mr: 1, verticalAlign: "middle" }} />
        Audit Trail - {auditData.total_entries} Event(s)
      </Typography>

      {auditData.audit_logs.map((log, idx) => (
        <Box key={idx}>
          <Box sx={{ display: "flex", alignItems: "center", gap: 1, py: 1 }}>
            <Chip label={log.action} color={ACTION_COLORS[log.action] || "default"} size="small" />
            <Typography variant="body2">by {log.performed_by}</Typography>
            <Typography variant="caption" color="text.secondary" sx={{ ml: "auto" }}>
              {new Date(log.timestamp).toLocaleString()}
            </Typography>
          </Box>
          {log.details && Object.keys(log.details).length > 0 && (
            <Typography variant="caption" color="text.secondary" sx={{ ml: 4 }}>
              {JSON.stringify(log.details)}
            </Typography>
          )}
          {idx < auditData.audit_logs.length - 1 && <Divider />}
        </Box>
      ))}
    </Paper>
  );
}