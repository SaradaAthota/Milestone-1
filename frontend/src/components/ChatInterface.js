import React, { useState, useEffect } from 'react';
import {
    Box,
    TextField,
    Button,
    Paper,
    Typography,
    List,
    ListItem,
    Chip,
    CircularProgress,
    Link,
    Divider
} from '@mui/material';
import SendIcon from '@mui/icons-material/Send';
import { queryAPI, getExampleQuestions } from '../services/api';

function ChatInterface() {
    const [messages, setMessages] = useState([]);
    const [input, setInput] = useState('');
    const [loading, setLoading] = useState(false);
    const [examples, setExamples] = useState([]);

    useEffect(() => {
        // Load example questions
        getExampleQuestions()
            .then(data => setExamples(data.examples || []))
            .catch(err => console.error('Error loading examples:', err));
    }, []);

    const handleSend = async () => {
        if (!input.trim() || loading) return;

        const userMessage = input.trim();
        setInput('');
        setMessages(prev => [...prev, { type: 'user', content: userMessage }]);
        setLoading(true);

        try {
            const response = await queryAPI(userMessage);
            setMessages(prev => [
                ...prev,
                {
                    type: 'assistant',
                    content: response.answer,
                    citation: response.citation,
                    isAdvisory: response.is_advisory,
                    educationalLink: response.educational_link
                }
            ]);
        } catch (error) {
            setMessages(prev => [
                ...prev,
                {
                    type: 'error',
                    content: 'Sorry, I encountered an error. Please try again.'
                }
            ]);
        } finally {
            setLoading(false);
        }
    };

    const handleExampleClick = (example) => {
        setInput(example);
    };

    const handleKeyPress = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSend();
        }
    };

    return (
        <Box>
            {/* Example Questions */}
            {examples.length > 0 && (
                <Box sx={{ mb: 3 }}>
                    <Typography variant="subtitle2" gutterBottom>
                        Example Questions:
                    </Typography>
                    <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
                        {examples.map((example, idx) => (
                            <Chip
                                key={idx}
                                label={example}
                                onClick={() => handleExampleClick(example)}
                                variant="outlined"
                                size="small"
                                sx={{ cursor: 'pointer' }}
                            />
                        ))}
                    </Box>
                </Box>
            )}

            {/* Messages */}
            <Paper
                elevation={2}
                sx={{
                    p: 2,
                    mb: 2,
                    minHeight: '400px',
                    maxHeight: '500px',
                    overflow: 'auto',
                    backgroundColor: '#f5f5f5'
                }}
            >
                {messages.length === 0 ? (
                    <Typography variant="body2" color="text.secondary" align="center">
                        Ask a question about HDFC Mutual Fund schemes to get started.
                    </Typography>
                ) : (
                    <List>
                        {messages.map((msg, idx) => (
                            <ListItem
                                key={idx}
                                sx={{
                                    display: 'flex',
                                    flexDirection: 'column',
                                    alignItems: msg.type === 'user' ? 'flex-end' : 'flex-start',
                                    mb: 2
                                }}
                            >
                                <Paper
                                    elevation={1}
                                    sx={{
                                        p: 2,
                                        maxWidth: '80%',
                                        backgroundColor:
                                            msg.type === 'user'
                                                ? '#1976d2'
                                                : msg.type === 'error'
                                                    ? '#ffebee'
                                                    : '#ffffff'
                                    }}
                                >
                                    <Typography
                                        variant="body1"
                                        sx={{
                                            color:
                                                msg.type === 'user' ? '#ffffff' : 'text.primary',
                                            whiteSpace: 'pre-wrap'
                                        }}
                                    >
                                        {msg.content}
                                    </Typography>
                                    {msg.citation && (
                                        <Box sx={{ mt: 1, pt: 1, borderTop: '1px solid #e0e0e0' }}>
                                            <Typography variant="caption" color="text.secondary">
                                                Source:{' '}
                                                <Link
                                                    href={msg.citation.url}
                                                    target="_blank"
                                                    rel="noopener noreferrer"
                                                    underline="hover"
                                                >
                                                    {msg.citation.title}
                                                </Link>
                                                {msg.citation.section && ` - ${msg.citation.section}`}
                                            </Typography>
                                            <Typography variant="caption" display="block" color="text.secondary">
                                                Last updated from sources: {msg.citation.last_updated}
                                            </Typography>
                                        </Box>
                                    )}
                                    {msg.educationalLink && (
                                        <Box sx={{ mt: 1 }}>
                                            <Link
                                                href={msg.educationalLink}
                                                target="_blank"
                                                rel="noopener noreferrer"
                                                variant="caption"
                                            >
                                                Learn more
                                            </Link>
                                        </Box>
                                    )}
                                </Paper>
                            </ListItem>
                        ))}
                        {loading && (
                            <ListItem>
                                <CircularProgress size={24} />
                            </ListItem>
                        )}
                    </List>
                )}
            </Paper>

            {/* Input */}
            <Box sx={{ display: 'flex', gap: 1 }}>
                <TextField
                    fullWidth
                    placeholder="Ask a question about mutual funds..."
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    onKeyPress={handleKeyPress}
                    disabled={loading}
                    variant="outlined"
                    size="small"
                />
                <Button
                    variant="contained"
                    onClick={handleSend}
                    disabled={loading || !input.trim()}
                    startIcon={<SendIcon />}
                >
                    Send
                </Button>
            </Box>
        </Box>
    );
}

export default ChatInterface;

