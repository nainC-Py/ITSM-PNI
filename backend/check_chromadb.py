"""
Quick diagnostic script to check ChromaDB status
"""
import os
import sys

current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from utils.chroma_client import ChromaClient
from config import CHROMA_COLLECTION_NAME, CHROMA_PERSIST_DIRECTORY

print("=" * 60)
print("ChromaDB Diagnostic Check")
print("=" * 60)

print(f"\n📁 Collection Name: {CHROMA_COLLECTION_NAME}")
print(f"📁 Persist Directory: {CHROMA_PERSIST_DIRECTORY}")

try:
    client = ChromaClient(
        incident_collection_name=CHROMA_COLLECTION_NAME,
        persist_directory=CHROMA_PERSIST_DIRECTORY
    )
    
    count = client.incident_collection.count()
    print(f"\n✅ ChromaDB Status: Connected")
    print(f"📊 Total Documents: {count:,}")
    
    if count == 0:
        print("\n⚠️  WARNING: ChromaDB is EMPTY!")
        print("   To populate it, run: python backend/utils/embed_and_store.py")
    elif count < 100:
        print(f"\n⚠️  WARNING: Only {count} documents. Expected more for full dataset.")
    else:
        print(f"\n✅ ChromaDB appears healthy with {count:,} documents")
        
    # Try a sample query
    print("\n🔍 Testing sample query...")
    results = client.find_similar("network connectivity issue", "ticket", top_k=5)
    if results and len(results['ids'][0]) > 0:
        print(f"✅ Query returned {len(results['ids'][0])} results")
        print(f"   Sample IDs: {results['ids'][0][:3]}")
    else:
        print("❌ Query returned no results")
        
except Exception as e:
    print(f"\n❌ Error: {e}")
    print(f"   Type: {type(e).__name__}")

print("\n" + "=" * 60)
