const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export const queryAPI = async (question) => {
    const response = await fetch(`${API_BASE_URL}/query`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ question }),
    });

    if (!response.ok) {
        throw new Error('Failed to get response');
    }

    return response.json();
};

export const getExampleQuestions = async () => {
    const response = await fetch(`${API_BASE_URL}/example-questions`);

    if (!response.ok) {
        throw new Error('Failed to get example questions');
    }

    return response.json();
};

