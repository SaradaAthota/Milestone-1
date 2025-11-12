"""
FastAPI application for Facts-Only MF Assistant.
"""

import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from app.models import QueryRequest, QueryResponse
from app.rag_pipeline import RAGPipeline
from app.safety_filter import is_advisory_question, get_safe_refusal_response

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Facts-Only MF Assistant API",
    description="RAG-based chatbot for factual mutual fund information",
    version="1.0.0"
)

# CORS configuration
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG pipeline
rag_pipeline = RAGPipeline()
educational_link = os.getenv("EDUCATIONAL_LINK", "https://www.amfiindia.com/investor-corner/faqs")


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "message": "Facts-Only MF Assistant API",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    """
    Process a user query and return factual answer with citation.
    
    Args:
        request: QueryRequest with user's question
        
    Returns:
        QueryResponse with answer, citation, and metadata
    """
    question = request.question.strip()
    
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    
    # Check if question is advisory
    if is_advisory_question(question):
        refusal = get_safe_refusal_response(question, educational_link)
        return QueryResponse(**refusal)
    
    # Process through RAG pipeline
    try:
        response = rag_pipeline.process_query(question)
        return response
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing query: {str(e)}"
        )


@app.get("/example-questions")
async def get_example_questions():
    """Get example questions for the UI."""
    return {
        "examples": [
            "What is the expense ratio of HDFC Bluechip Fund?",
            "What is the ELSS lock-in period?",
            "What is the minimum SIP amount for HDFC Flexi Cap Fund?",
            "What is the exit load for HDFC TaxSaver Fund?",
            "What is the riskometer rating for HDFC Balanced Advantage Fund?",
            "How to download capital gains statement?"
        ]
    }

