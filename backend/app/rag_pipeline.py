"""
RAG pipeline combining retrieval and generation.
"""

import os
from typing import List, Dict
from openai import OpenAI
from app.retrieval import VectorRetriever
from app.models import QueryResponse, Citation


class RAGPipeline:
    """RAG pipeline for generating factual answers with citations."""
    
    def __init__(self):
        self.retriever = VectorRetriever()
        self.openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = os.getenv("OPENAI_MODEL", "gpt-4")
    
    def generate_answer(self, question: str, context_chunks: List[Dict]) -> str:
        """
        Generate answer using LLM with retrieved context.
        
        Args:
            question: User's question
            context_chunks: Retrieved document chunks
            
        Returns:
            Generated answer (≤3 sentences)
        """
        # Build context from retrieved chunks
        context = "\n\n".join([
            f"Source: {chunk['metadata']['title']}\n"
            f"URL: {chunk['metadata']['url']}\n"
            f"Content: {chunk['content']}"
            for chunk in context_chunks
        ])
        
        # Construct prompt
        prompt = f"""You are a factual assistant for mutual fund information. Answer questions using ONLY the provided context from verified sources (AMC, SEBI, AMFI).

Rules:
1. Answer must be ≤3 sentences
2. Be concise and factual
3. Use only information from the provided context
4. If information is not in context, say "I don't have that information in my verified sources"
5. Do NOT provide investment advice, recommendations, or comparisons
6. Include specific facts like numbers, dates, percentages when available

Context:
{context}

Question: {question}

Answer (≤3 sentences, factual only):"""
        
        # Generate response
        response = self.openai_client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a factual assistant that provides concise, citation-backed answers about mutual funds from verified sources."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            max_tokens=200
        )
        
        answer = response.choices[0].message.content.strip()
        return answer
    
    def process_query(self, question: str) -> QueryResponse:
        """
        Process a user query through the RAG pipeline.
        
        Args:
            question: User's question
            
        Returns:
            QueryResponse with answer and citation
        """
        # Retrieve relevant chunks
        retrieved_chunks = self.retriever.retrieve(question, top_k=3)
        
        if not retrieved_chunks:
            return QueryResponse(
                answer="I don't have information about that in my verified sources. Please check the official AMC, SEBI, or AMFI websites.",
                citation=Citation(
                    url="https://www.amfiindia.com",
                    title="AMFI India",
                    section="General",
                    last_updated="Nov 2024"
                ),
                is_advisory=False
            )
        
        # Use the best matching chunk for citation
        best_chunk = retrieved_chunks[0]
        
        # Generate answer
        answer = self.generate_answer(question, retrieved_chunks)
        
        # Build citation
        citation = Citation(
            url=best_chunk["metadata"]["url"],
            title=best_chunk["metadata"]["title"],
            section=best_chunk["metadata"].get("section"),
            last_updated=best_chunk["metadata"].get("last_updated", "Nov 2024")
        )
        
        return QueryResponse(
            answer=answer,
            citation=citation,
            is_advisory=False
        )

