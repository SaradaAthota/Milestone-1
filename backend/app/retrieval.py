"""
Pinecone vector store retrieval for RAG pipeline.
"""

import os
from typing import List, Dict, Optional
from pinecone import Pinecone, ServerlessSpec
from openai import OpenAI
from app.models import DocumentChunk


class VectorRetriever:
    """Handles vector similarity search using Pinecone."""
    
    def __init__(self):
        self.pinecone_api_key = os.getenv("PINECONE_API_KEY")
        self.index_name = os.getenv("PINECONE_INDEX_NAME", "mf-assistant-index")
        self.openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
        # Initialize Pinecone (new API)
        pc = Pinecone(api_key=self.pinecone_api_key)
        self.index = pc.Index(self.index_name)
    
    def get_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for text using OpenAI.
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector
        """
        response = self.openai_client.embeddings.create(
            model="text-embedding-ada-002",
            input=text
        )
        return response.data[0].embedding
    
    def retrieve(self, query: str, top_k: int = 3) -> List[Dict]:
        """
        Retrieve relevant document chunks for a query.
        
        Args:
            query: User's question
            top_k: Number of results to return
            
        Returns:
            List of relevant document chunks with metadata
        """
        # Generate query embedding
        query_embedding = self.get_embedding(query)
        
        # Search Pinecone
        results = self.index.query(
            vector=query_embedding,
            top_k=top_k,
            include_metadata=True
        )
        
        # Format results
        retrieved_chunks = []
        matches = results.get('matches', []) if isinstance(results, dict) else (results.matches if hasattr(results, 'matches') else [])
        
        for match in matches:
            # Handle both dict and object formats
            if isinstance(match, dict):
                metadata = match.get("metadata", {})
                score = match.get("score", 0.0)
            else:
                metadata = getattr(match, 'metadata', {})
                score = getattr(match, 'score', 0.0)
            
            chunk = {
                "content": metadata.get("content", ""),
                "metadata": {
                    "url": metadata.get("url", ""),
                    "title": metadata.get("title", ""),
                    "section": metadata.get("section", ""),
                    "last_updated": metadata.get("last_updated", ""),
                    "scheme": metadata.get("scheme", ""),
                    "score": score
                }
            }
            retrieved_chunks.append(chunk)
        
        return retrieved_chunks

