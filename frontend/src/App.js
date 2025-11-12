import React from 'react';
import { Container, Typography, Box } from '@mui/material';
import ChatInterface from './components/ChatInterface';
import Disclaimer from './components/Disclaimer';

function App() {
    return (
        <Container maxWidth="md" sx={{ py: 4 }}>
            <Box sx={{ mb: 4, textAlign: 'center' }}>
                <Typography variant="h3" component="h1" gutterBottom>
                    Facts-Only MF Assistant
                </Typography>
                <Typography variant="subtitle1" color="text.secondary">
                    Get factual information about HDFC Mutual Fund schemes
                </Typography>
            </Box>

            <ChatInterface />

            <Disclaimer />
        </Container>
    );
}

export default App;

