"""
Data ingestion script to process documents and populate MongoDB and Pinecone.
"""

import os
import sys
import json
from pathlib import Path
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from pymongo import MongoClient
from openai import OpenAI
from app.retrieval import VectorRetriever

load_dotenv()

# Initialize clients
mongo_client = MongoClient(os.getenv("MONGODB_URI"))
db = mongo_client[os.getenv("MONGODB_DB_NAME", "mf_assistant")]
collection = db.documents

openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
retriever = VectorRetriever()


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list:
    """
    Split text into chunks with overlap.
    
    Args:
        text: Text to chunk
        chunk_size: Size of each chunk
        overlap: Overlap between chunks
        
    Returns:
        List of text chunks
    """
    words = text.split()
    chunks = []
    
    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
    
    return chunks


def process_document(file_path: str, metadata: dict):
    """
    Process a document and store in MongoDB and Pinecone.
    
    Args:
        file_path: Path to document file
        metadata: Document metadata (url, title, etc.)
    """
    print(f"Processing: {file_path}")
    
    # Read document content (simplified - in production, use Docling)
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Chunk the document
    chunks = chunk_text(content)
    
    # Process each chunk
    for idx, chunk in enumerate(chunks):
        # Generate embedding
        embedding = retriever.get_embedding(chunk)
        
        # Prepare metadata
        chunk_metadata = {
            "content": chunk,
            "url": metadata.get("url", ""),
            "title": metadata.get("title", ""),
            "section": metadata.get("section", ""),
            "last_updated": metadata.get("last_updated", "Nov 2024"),
            "scheme": metadata.get("scheme", ""),
            "chunk_index": idx,
            "total_chunks": len(chunks)
        }
        
        # Store in MongoDB
        doc_id = f"{metadata.get('url', 'unknown')}_{idx}"
        collection.insert_one({
            "_id": doc_id,
            **chunk_metadata
        })
        
        # Store in Pinecone (new API format)
        try:
            retriever.index.upsert(
                vectors=[(doc_id, embedding, chunk_metadata)]
            )
        except Exception as e:
            print(f"Warning: Error upserting to Pinecone: {e}")
            print(f"Trying alternative format...")
            # Alternative format for newer Pinecone API
            retriever.index.upsert(
                vectors=[{
                    "id": doc_id,
                    "values": embedding,
                    "metadata": chunk_metadata
                }]
            )
    
    print(f"Processed {len(chunks)} chunks from {file_path}")


def main():
    """Main ingestion function."""
    data_dir = Path(__file__).parent.parent / "data" / "processed"
    sources_file = Path(__file__).parent.parent / "data" / "sources.csv"
    
    # Read sources metadata
    sources = []
    if sources_file.exists():
        import csv
        with open(sources_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            sources = list(reader)
    
    # Process each source
    for source in sources:
        file_name = source.get("file_name", "")
        if file_name:
            file_path = data_dir / file_name
            if file_path.exists():
                process_document(str(file_path), source)
    
    print("Ingestion complete!")


if __name__ == "__main__":
    main()

