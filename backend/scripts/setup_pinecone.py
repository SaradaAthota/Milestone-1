"""
Script to create Pinecone index for MF Assistant.
Run this script once to set up the Pinecone index.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

load_dotenv()

try:
    from pinecone import Pinecone, ServerlessSpec
except ImportError:
    print("Error: pinecone-client not installed. Run: pip install pinecone-client")
    sys.exit(1)


def create_pinecone_index():
    """Create Pinecone index if it doesn't exist."""
    
    # Get configuration
    api_key = os.getenv("PINECONE_API_KEY")
    if not api_key:
        print("Error: PINECONE_API_KEY not found in .env file")
        print("Please add your Pinecone API key to backend/.env")
        sys.exit(1)
    
    # Initialize Pinecone
    try:
        pc = Pinecone(api_key=api_key)
    except Exception as e:
        print(f"Error connecting to Pinecone: {e}")
        sys.exit(1)
    
    # Index configuration
    index_name = os.getenv("PINECONE_INDEX_NAME", "mf-assistant-index")
    dimension = 1536  # OpenAI text-embedding-ada-002 dimension
    metric = "cosine"
    
    print(f"Checking for index: {index_name}")
    
    # Check if index already exists
    try:
        existing_indexes = [index.name for index in pc.list_indexes()]
        
        if index_name in existing_indexes:
            print(f"✅ Index '{index_name}' already exists!")
            index = pc.Index(index_name)
            stats = index.describe_index_stats()
            print(f"   Status: Ready")
            print(f"   Dimensions: {dimension}")
            print(f"   Metric: {metric}")
            print(f"   Vector count: {stats.get('total_vector_count', 0)}")
            return True
    except Exception as e:
        print(f"Warning: Could not list indexes: {e}")
    
    # Create index if it doesn't exist
    print(f"Creating index '{index_name}'...")
    
    try:
        # For free tier, use serverless spec
        pc.create_index(
            name=index_name,
            dimension=dimension,
            metric=metric,
            spec=ServerlessSpec(
                cloud="aws",  # Options: "aws", "gcp", "azure"
                region="us-east-1"  # Choose your preferred region
            )
        )
        print(f"✅ Index '{index_name}' created successfully!")
        print(f"   Dimensions: {dimension}")
        print(f"   Metric: {metric}")
        return True
        
    except Exception as e:
        error_msg = str(e)
        if "already exists" in error_msg.lower():
            print(f"✅ Index '{index_name}' already exists (created elsewhere)")
            return True
        elif "unauthorized" in error_msg.lower() or "invalid" in error_msg.lower():
            print(f"❌ Error: Invalid API key or unauthorized")
            print(f"   Please check your PINECONE_API_KEY in .env file")
        else:
            print(f"❌ Error creating index: {e}")
            print(f"\nTroubleshooting:")
            print(f"1. Check your API key is correct")
            print(f"2. Verify you have permission to create indexes")
            print(f"3. Check if you've reached free tier limit (1 index)")
            print(f"4. Try creating the index manually in Pinecone console")
        return False


def verify_index():
    """Verify the index is accessible."""
    api_key = os.getenv("PINECONE_API_KEY")
    index_name = os.getenv("PINECONE_INDEX_NAME", "mf-assistant-index")
    
    try:
        pc = Pinecone(api_key=api_key)
        index = pc.Index(index_name)
        stats = index.describe_index_stats()
        
        print(f"\n📊 Index Statistics:")
        print(f"   Name: {index_name}")
        print(f"   Total vectors: {stats.get('total_vector_count', 0)}")
        print(f"   Dimensions: {stats.get('dimension', 'N/A')}")
        
        return True
    except Exception as e:
        print(f"❌ Error verifying index: {e}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("Pinecone Index Setup for Facts-Only MF Assistant")
    print("=" * 60)
    print()
    
    if create_pinecone_index():
        print()
        verify_index()
        print()
        print("✅ Setup complete! You can now run data ingestion:")
        print("   python scripts/ingest_data.py")
    else:
        print()
        print("❌ Setup failed. Please check the errors above.")
        sys.exit(1)

