import React from 'react';
import { Box, Typography, Paper } from '@mui/material';
import WarningIcon from '@mui/icons-material/Warning';

function Disclaimer() {
    return (
        <Paper
            elevation={1}
            sx={{
                mt: 4,
                p: 2,
                backgroundColor: '#fff3cd',
                border: '1px solid #ffc107'
            }}
        >
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                <WarningIcon color="warning" />
                <Typography variant="subtitle2" fontWeight="bold">
                    Disclaimer
                </Typography>
            </Box>
            <Typography variant="body2" color="text.secondary">
                <strong>Facts-only. No investment advice.</strong> This assistant provides
                factual information from verified public sources (AMC, SEBI, AMFI) only.
                It does not provide investment advice, recommendations, or comparisons.
                Please consult a qualified financial advisor before making investment decisions.
            </Typography>
        </Paper>
    );
}

export default Disclaimer;

