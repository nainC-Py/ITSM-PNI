import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer, CrossEncoder
import os
import numpy as np  # Add for softmax normalization

class ChromaClient:
    def __init__(self, 
                 incident_collection_name,
                 persist_directory,
                 ):
        
        print("⚙️ Initializing ChromaClient...")
        os.makedirs(persist_directory, exist_ok=True)
        self.client = chromadb.Client(Settings(is_persistent=True, persist_directory=persist_directory))
        
        # Upgraded to more powerful embedding model
        self.embedding_model = SentenceTransformer("sentence-transformers/all-mpnet-base-v2")
        # Upgraded to better reranker (L-12 instead of L-6)
        self.reranker = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-12-v2', device='cpu')
        self.incident_collection = self._get_or_create_collection(incident_collection_name)

    def _get_or_create_collection(self, name):
        collection_names = [col.name for col in self.client.list_collections()]
        if name not in collection_names:
            print(f"🆕 Creating new collection: {name}")
            return self.client.create_collection(name=name)
        else:
            print(f"✅ Using existing collection: {name}")
            return self.client.get_collection(name=name)

    def _resolve_collection(self, collection_type: str):
        if collection_type == "ticket":
            return self.incident_collection
        else:
            raise ValueError("Invalid collection_type: must be 'ticket' or 'problem'")

    def add_documents(self, collection_type: str, ids, descriptions):
        collection = self._resolve_collection(collection_type)
        
        # Process in batches for efficiency with large datasets
        batch_size = 128  # Larger batch size for faster processing
        all_embeddings = []
        
        for i in range(0, len(descriptions), batch_size):
            batch = descriptions[i:i+batch_size]
            batch_embeddings = self.embedding_model.encode(batch)
            all_embeddings.extend(batch_embeddings)
        
        metadatas = [{"description": desc} for desc in descriptions]
        collection.add(ids=ids, embeddings=all_embeddings, metadatas=metadatas)

    def find_similar(self, query_text: str, collection_type: str = "ticket", top_k=100):
        """
        Perform a two-stage semantic search:
        1. Retrieve candidates using vector similarity from the specified collection.
        2. Rerank using cross-encoder based on textual relevance.
        
        Returns IDs, reranked scores (normalized), and metadata.
        """
        # Step 1: Retrieve collection
        collection = self._resolve_collection(collection_type)
        query_text = query_text.strip()  # Clean up query
        query_embedding = self.embedding_model.encode([query_text])[0]

        # Step 2: Retrieve more candidates for better coverage
        initial = collection.query(query_embeddings=[query_embedding], n_results=80)  # Increased from 40

        candidate_ids = initial.get("ids", [[]])[0]
        candidate_metas = initial.get("metadatas", [[]])[0]

        if not candidate_ids:
            print("⚠️ No similar documents found in collection:", collection_type)
            return {"ids": [[]], "distances": [[]], "metadatas": [[]]}

        # Step 3: Prepare for reranking
        candidate_descriptions = [meta.get("description", "") for meta in candidate_metas]
        
        # Process in batches for more efficient reranking
        batch_size = 32
        all_scores = []
        
        for i in range(0, len(candidate_descriptions), batch_size):
            batch_desc = candidate_descriptions[i:i+batch_size]
            batch_pairs = [(query_text, desc) for desc in batch_desc]
            batch_scores = self.reranker.predict(batch_pairs)
            all_scores.extend(batch_scores)
        
        rerank_scores = all_scores

        # Step 4: Use softmax normalization for better score distribution
        exp_scores = np.exp(rerank_scores - np.max(rerank_scores))  # Subtract max for numerical stability
        softmax_scores = exp_scores / exp_scores.sum()
        
        # Step 5: Sort by reranked scores
        sorted_indices = sorted(range(len(softmax_scores)), key=lambda i: softmax_scores[i], reverse=True)[:top_k]

        reranked_results = {
            "ids": [[candidate_ids[i] for i in sorted_indices]],
            "distances": [[softmax_scores[i] for i in sorted_indices]],
            "metadatas": [[candidate_metas[i] for i in sorted_indices]],
        }
        return reranked_results

