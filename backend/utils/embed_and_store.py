import os
import sys
# Fix the import path
current_dir = os.path.dirname(os.path.abspath(__file__))  # utils dir
backend_dir = os.path.dirname(current_dir)  # backend dir
project_root = os.path.dirname(backend_dir)  # project root

# Add both backend and project root to path
sys.path.insert(0, backend_dir)
sys.path.insert(0, project_root)

import time
from tqdm import tqdm

# Now try imports with proper paths
try:
    # When running as module from project root
    from utils.csv_processor import CsvProcessor
    from utils.chroma_client import ChromaClient
    from utils.text_preprocessor import TextPreprocessor
    from config import (
        CSV_FILE_PATH,
        CHROMA_COLLECTION_NAME,
        CHROMA_PERSIST_DIRECTORY,
    )
except ImportError:
    # When running directly from utils directory
    from csv_processor import CsvProcessor
    from chroma_client import ChromaClient
    from text_preprocessor import TextPreprocessor
    # For config, we need to import from parent directory
    sys.path.append(backend_dir)
    from config import (
        CSV_FILE_PATH,
        CHROMA_COLLECTION_NAME,
        CHROMA_PERSIST_DIRECTORY,
    )

def embed_documents(doc_type, df, chroma_client, preprocessor, batch_size=5000):
    ids = df['Number'].astype(str).tolist()
    
    # Check if 'Close notes' exists, otherwise use 'Short description'
    if 'Close notes' in df.columns:
        descriptions_col = 'Close notes'
    else:
        descriptions_col = 'Short description'
        
    print(f"Using '{descriptions_col}' column for embeddings")
    descriptions = df[descriptions_col].astype(str).tolist()
    total_batches = (len(ids) + batch_size - 1) // batch_size

    print(f"🗂️ Embedding {len(ids)} {doc_type}s in {total_batches} batches...")

    for i in range(0, len(ids), batch_size):
        batch_ids = ids[i:i+batch_size]
        batch_descs = [preprocessor.preprocess(d) for d in descriptions[i:i+batch_size]]

        print(f"→ [{doc_type}] Batch {i//batch_size + 1}/{total_batches}")
        chroma_client.add_documents(doc_type, batch_ids, batch_descs)

        if i == 0:
            print(f"\n🔍 Sample {doc_type} preprocessing:")
            for orig, proc in zip(descriptions[:3], batch_descs[:3]):
                print(f"Original: {orig}")
                print(f"Processed: {proc}")
                print("-" * 50)

def main():
    print("🔧 Loading data and initializing components...")

    # We already set up project_root at the top of the file
    # Use it to ensure paths work correctly regardless of where the script is run from
    if CSV_FILE_PATH.startswith(os.sep) or (os.name == 'nt' and ':' in CSV_FILE_PATH):
        # If CSV_FILE_PATH is already absolute, use it directly
        csv_path = CSV_FILE_PATH
    else:
        # Otherwise, join with project root
        csv_path = os.path.join(project_root, CSV_FILE_PATH)
    
    if CHROMA_PERSIST_DIRECTORY.startswith(os.sep) or (os.name == 'nt' and ':' in CHROMA_PERSIST_DIRECTORY):
        # If CHROMA_PERSIST_DIRECTORY is already absolute, use it directly
        persist_dir = CHROMA_PERSIST_DIRECTORY
    else:
        # Otherwise, join with project root
        persist_dir = os.path.join(project_root, CHROMA_PERSIST_DIRECTORY)
    
    print(f"Loading CSV from: {csv_path}")
    processor = CsvProcessor(csv_path)
    tickets_df = processor.get_tickets()
    preprocessor = TextPreprocessor()

    chroma = ChromaClient(
        incident_collection_name = CHROMA_COLLECTION_NAME,
        persist_directory = persist_dir,
    )

    if not tickets_df.empty:
        embed_documents("ticket", tickets_df, chroma, preprocessor)
    else:
        print("Warning: No tickets found in the CSV file")

    print("✅ All tickets embedded successfully.")

if __name__ == "__main__":
    t0 = time.time()
    main()
    print(f"⏱️ Done in {time.time() - t0:.2f} seconds")
