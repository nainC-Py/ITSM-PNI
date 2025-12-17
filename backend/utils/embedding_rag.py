"""
Standalone Embedding Creator and Cache Manager for IT Ticket System

This module creates embeddings for IT tickets and caches them for later use.
It includes proper API rate limiting, error handling, and batch processing.
"""

import os
import pickle
import time
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import pandas as pd
import numpy as np
import faiss
from dotenv import load_dotenv
from pydantic import SecretStr
from langchain_openai import AzureOpenAIEmbeddings
import sys
from pathlib import Path

# Add the backend directory to the path
sys.path.append(str(Path(__file__).parent.parent))
from config import client, embeddings

# Load environment variables
load_dotenv()

# Configure logging
backend_dir = Path(__file__).parent.parent
log_path = backend_dir / "embedding_creation.log"
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_path),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class TicketData:
    """Data structure for IT ticket information"""
    ticket_number: str
    short_description: str
    description: str
    resolution: str = ""
    priority: str = ""
    state: str = ""
    assignment_group: str = ""
    category: str = ""
    subcategory: str = ""
    caller_id: str = ""
    resolved_by: str = ""
    created_at: str = ""
    resolved_at: str = ""
    
    # Additional fields from full_data.csv
    configuration_item: str = ""
    lob: str = ""
    assigned_to: str = ""
    business_resolve_time: str = ""
    close_cd: str = ""
    linked_problem: str = ""
    
    # Additional fields from Problem_Data.csv
    created_by: str = ""
    related_incidents: str = ""
    actual_start: str = ""
    actual_end: str = ""
    activity_due: str = ""
    business_duration: str = ""
    known_error: str = ""
    
    # Raw data storage for any additional columns
    raw_data: dict = None
    
    def to_document_content(self) -> str:
        """Convert ticket data to searchable document content"""
        content = f"""
Ticket: {self.ticket_number}
Summary: {self.short_description}
Description: {self.description}
Resolution: {self.resolution}
Priority: {self.priority}
State: {self.state}
Assignment Group: {self.assignment_group}
Category: {self.category}
Subcategory: {self.subcategory}
Caller: {self.caller_id}
Resolved By: {self.resolved_by}
Created: {self.created_at}
Resolved: {self.resolved_at}
"""
        
        # Add additional fields if they have content
        additional_content = []
        
        if self.configuration_item:
            additional_content.append(f"Configuration Item: {self.configuration_item}")
        if self.lob:
            additional_content.append(f"LOB: {self.lob}")
        if self.assigned_to:
            additional_content.append(f"Assigned To: {self.assigned_to}")
        if self.linked_problem:
            additional_content.append(f"Linked Problem: {self.linked_problem}")
        if self.related_incidents:
            additional_content.append(f"Related Incidents: {self.related_incidents}")
        if self.known_error:
            additional_content.append(f"Known Error: {self.known_error}")
        
        # Add the additional content if any exists
        if additional_content:
            content += "\n" + "\n".join(additional_content)
        
        return content.strip()


class AzureEmbeddingClient:
    """
    Azure OpenAI embedding client with rate limiting and error handling
    """
    
    def __init__(self):
        """Initialize Azure OpenAI embeddings with rate limiting"""
        # Rate limiting configuration
        self.requests_per_minute = 6000  # Updated to match actual rate limit
        self.tokens_per_minute = 1000000  # 1,000,000 tokens per minute
        self.max_batch_size = 16  # Azure embedding API batch limit
        self.request_times = []
        self.min_request_interval = 60.0 / self.requests_per_minute  # seconds between requests
        
        
        # Initialize embeddings client
        self.embedding_client = embeddings
        
        logger.info("[SUCCESS] Azure OpenAI embedding client initialized successfully")
    
    def _rate_limit_delay(self) -> None:
        """Implement rate limiting with exponential backoff"""
        current_time = time.time()
        
        # Clean old request times (older than 1 minute)
        self.request_times = [t for t in self.request_times if current_time - t < 60]
        
        # Check if we need to wait
        if len(self.request_times) >= self.requests_per_minute:
            sleep_time = 60 - (current_time - self.request_times[0]) + 1
            if sleep_time > 0:
                logger.warning(f"Rate limit reached, sleeping for {sleep_time:.2f} seconds")
                time.sleep(sleep_time)
        
        # Ensure minimum interval between requests
        if self.request_times:
            time_since_last = current_time - self.request_times[-1]
            if time_since_last < self.min_request_interval:
                sleep_time = self.min_request_interval - time_since_last
                time.sleep(sleep_time)
        
        # Record this request time
        self.request_times.append(time.time())
    
    def embed_batch(self, texts: List[str], max_retries: int = 3) -> List[List[float]]:
        """
        Embed a batch of texts with error handling and retries
        
        Args:
            texts: List of text strings to embed
            max_retries: Maximum number of retry attempts
            
        Returns:
            List of embedding vectors
        """
        for attempt in range(max_retries + 1):
            try:
                # Apply rate limiting
                self._rate_limit_delay()
                
                # Make the API call
                embeddings = self.embedding_client.embed_documents(texts)
                
                # Validate embeddings
                if not embeddings or len(embeddings) != len(texts):
                    raise ValueError(f"Invalid embedding response: got {len(embeddings) if embeddings else 0} embeddings for {len(texts)} texts")
                
                return embeddings
                
            except Exception as e:
                if attempt < max_retries:
                    wait_time = (2 ** attempt) * 2  # Exponential backoff: 2, 4, 8 seconds
                    logger.warning(f"Embedding attempt {attempt + 1} failed: {e}. Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    logger.error(f"[ERROR] Failed to generate embeddings after {max_retries + 1} attempts: {e}")
                    # Return zero vectors as fallback
                    return [[0.0] * 1536 for _ in texts]  # Assuming 1536-dim embeddings
    
    def embed_query(self, query: str) -> List[float]:
        """Embed a single query string"""
        try:
            self._rate_limit_delay()
            return self.embedding_client.embed_query(query)
        except Exception as e:
            logger.error(f"[ERROR] Failed to embed query: {e}")
            return [0.0] * 1536  # Return zero vector as fallback


class EmbeddingCreator:
    """
    Main class for creating and caching ticket embeddings
    """
    
    def __init__(self, cache_dir: str = "cache"):
        """
        Initialize the embedding creator
        
        Args:
            cache_dir: Directory to store cached files
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        
        # Cache file paths
        self.tickets_cache_path = self.cache_dir / "tickets.pkl"
        self.embeddings_cache_path = self.cache_dir / "embeddings.pkl"
        self.index_cache_path = self.cache_dir / "faiss_index.bin"
        
        # Initialize embedding client
        self.embedding_client = AzureEmbeddingClient()
        
        # Data storage
        self.tickets: List[TicketData] = []
        self.embeddings: Optional[np.ndarray] = None
        self.faiss_index: Optional[faiss.Index] = None
        
        logger.info(f"[SUCCESS] EmbeddingCreator initialized with cache directory: {cache_dir}")
    
    def load_tickets_from_csv(self, csv_path: str, max_tickets: Optional[int] = None) -> None:
        """
        Load ticket data from CSV file
        
        Args:
            csv_path: Path to the CSV file containing ticket data
            max_tickets: Maximum number of tickets to load (for testing)
        """
        try:
            logger.info(f"[INFO] Loading tickets from {csv_path}")
            
            if not Path(csv_path).exists():
                raise FileNotFoundError(f"CSV file not found: {csv_path}")
            
            # Read CSV file
            df = pd.read_csv(csv_path)
            
            # Limit tickets if specified
            if max_tickets:
                df = df.head(max_tickets)
                logger.info(f"[INFO] Limited to {max_tickets} tickets for processing")
            
            # Convert to TicketData objects
            self.tickets = []
            for _, row in df.iterrows():
                # Store raw data for potential future use
                raw_data = row.to_dict()
                
                # Map fields based on exact column names from both CSV files
                ticket = TicketData(
                    # Basic fields
                    ticket_number=str(row.get('Number', '')),
                    short_description=str(row.get('Short description', '')),
                    # Description is missing in both CSVs, use additional comments or work notes if available
                    description=str(row.get('Additional comments', '') or row.get('Work notes', '')),
                    resolution=str(row.get('Close notes', '')),
                    priority=str(row.get('Priority', '')),
                    state=str(row.get('State', '')),
                    assignment_group=str(row.get('Assignment group', '')),
                    category=str(row.get('Category', '')),
                    subcategory=str(row.get('Subcategory', '')),
                    caller_id=str(row.get('Requested By', '') or row.get('Created by', '')),
                    resolved_by=str(row.get('Resolved by', '') or row.get('Name', '')),
                    created_at=str(row.get('Created Date', '') or row.get('Created', '')),
                    resolved_at=str(row.get('Resolved Date', '') or row.get('Actual end', '')),
                    
                    # Additional fields from full_data.csv
                    configuration_item=str(row.get('Configuration item', '')),
                    lob=str(row.get('LOB', '')),
                    assigned_to=str(row.get('Assigned to', '')),
                    business_resolve_time=str(row.get('Business resolve time', '')),
                    close_cd=str(row.get('Close CD', '')),
                    linked_problem=str(row.get('Linked Problem No.', '')),
                    
                    # Additional fields from Problem_Data.csv
                    created_by=str(row.get('Created by', '')),
                    related_incidents=str(row.get('Related Incidents', '')),
                    actual_start=str(row.get('Actual start', '')),
                    actual_end=str(row.get('Actual end', '')),
                    activity_due=str(row.get('Activity due', '')),
                    business_duration=str(row.get('Business duration', '')),
                    known_error=str(row.get('Known error', '')),
                    
                    # Store all raw data
                    raw_data=raw_data
                )
                self.tickets.append(ticket)
            
            logger.info(f"[SUCCESS] Loaded {len(self.tickets)} tickets from CSV")
            
            # Cache the tickets
            self._cache_tickets()
            
        except Exception as e:
            logger.error(f"[ERROR] Error loading tickets from CSV: {e}")
            raise
    
    def _cache_tickets(self) -> None:
        """Cache ticket data to pickle file"""
        try:
            with open(self.tickets_cache_path, 'wb') as f:
                pickle.dump(self.tickets, f)
            logger.info(f"[SAVED] Cached {len(self.tickets)} tickets to {self.tickets_cache_path}")
        except Exception as e:
            logger.error(f"[ERROR] Error caching tickets: {e}")
            raise
    
    def create_embeddings(self, batch_size: int = 10) -> None:
        """
        Create embeddings for all loaded tickets
        
        Args:
            batch_size: Number of tickets to process in each batch
        """
        if not self.tickets:
            raise ValueError("No tickets loaded. Call load_tickets_from_csv() first.")
        
        try:
            logger.info(f"[START] Starting embedding creation for {len(self.tickets)} tickets")
            logger.info(f"[INFO] Processing in batches of {batch_size}")
            
            # Prepare texts for embedding
            texts = []
            for i, ticket in enumerate(self.tickets):
                text = ticket.to_document_content()
                # Ensure text is not empty
                if not text.strip():
                    text = f"Ticket {ticket.ticket_number}: No description available"
                texts.append(text)
                
                if (i + 1) % 1000 == 0:
                    logger.info(f"[INFO] Prepared {i + 1}/{len(self.tickets)} texts")
            
            # Generate embeddings in batches
            all_embeddings = []
            total_batches = (len(texts) + batch_size - 1) // batch_size
            
            start_time = time.time()
            
            for i in range(0, len(texts), batch_size):
                batch = texts[i:i + batch_size]
                batch_num = (i // batch_size) + 1
                
                logger.info(f"[PROGRESS] Processing batch {batch_num}/{total_batches} ({len(batch)} items)")
                
                # Get embeddings for this batch
                batch_embeddings = self.embedding_client.embed_batch(batch)
                all_embeddings.extend(batch_embeddings)
                
                # Progress update
                if batch_num % 10 == 0:
                    elapsed = time.time() - start_time
                    avg_time_per_batch = elapsed / batch_num
                    remaining_batches = total_batches - batch_num
                    eta = remaining_batches * avg_time_per_batch
                    logger.info(f"[TIME] Progress: {batch_num}/{total_batches} batches | ETA: {eta/60:.1f} minutes")
            
            end_time = time.time()
            logger.info(f"[SUCCESS] Embedding generation completed in {(end_time - start_time)/60:.2f} minutes")
            
            # Convert to numpy array and validate
            embs = np.array(all_embeddings).astype("float32")
            
            # Handle any zero embeddings (from failed requests)
            zero_mask = np.all(embs == 0, axis=1)
            if np.any(zero_mask):
                num_zeros = np.sum(zero_mask)
                logger.warning(f"[WARNING] Found {num_zeros} zero embeddings. Replacing with random vectors.")
                # Replace zero embeddings with small random vectors
                for i in np.where(zero_mask)[0]:
                    embs[i] = np.random.normal(0, 0.01, embs.shape[1]).astype("float32")
            
            # Normalize embeddings for cosine similarity
            faiss.normalize_L2(embs)
            self.embeddings = embs
            
            logger.info(f"[INFO] Created {len(embs)} embeddings with dimension {embs.shape[1]}")
            
        except Exception as e:
            logger.error(f"[ERROR] Error creating embeddings: {e}")
            raise
    
    def create_faiss_index(self) -> None:
        """Create FAISS index from embeddings"""
        if self.embeddings is None:
            raise ValueError("No embeddings available. Call create_embeddings() first.")
        
        try:
            logger.info("[BUILD] Building FAISS index...")
            
            # Create FAISS index (Inner Product for normalized vectors = cosine similarity)
            self.faiss_index = faiss.IndexFlatIP(self.embeddings.shape[1])
            self.faiss_index.add(self.embeddings)
            
            logger.info(f"[SUCCESS] Built FAISS index with {self.faiss_index.ntotal} vectors")
            
        except Exception as e:
            logger.error(f"[ERROR] Error creating FAISS index: {e}")
            raise
    
    def save_cache(self) -> None:
        """Save embeddings and FAISS index to cache files"""
        if self.embeddings is None or self.faiss_index is None:
            raise ValueError("No embeddings or index to save. Create them first.")
        
        try:
            logger.info("[SAVE] Saving embeddings and index to cache...")
            
            # Save embeddings
            with open(self.embeddings_cache_path, 'wb') as f:
                pickle.dump({'embeddings': self.embeddings}, f)
            
            # Save FAISS index
            faiss.write_index(self.faiss_index, str(self.index_cache_path))
            
            # Get file sizes for logging
            emb_size = self.embeddings_cache_path.stat().st_size / (1024 * 1024)  # MB
            idx_size = self.index_cache_path.stat().st_size / (1024 * 1024)  # MB
            
            logger.info(f"[SUCCESS] Cache saved successfully:")
            logger.info(f"   [FILE] Embeddings: {emb_size:.2f} MB")
            logger.info(f"   [FILE] FAISS Index: {idx_size:.2f} MB")
            
        except Exception as e:
            logger.error(f"[ERROR] Error saving cache: {e}")
            raise
    
    def load_cache(self) -> bool:
        """
        Load embeddings and FAISS index from cache
        
        Returns:
            True if cache loaded successfully, False otherwise
        """
        try:
            if not (self.embeddings_cache_path.exists() and self.index_cache_path.exists()):
                logger.info("[INFO] No cache files found")
                return False
            
            logger.info("[LOAD] Loading embeddings and index from cache...")
            
            # Load embeddings
            with open(self.embeddings_cache_path, 'rb') as f:
                cached_data = pickle.load(f)
                self.embeddings = cached_data['embeddings']
            
            # Load FAISS index
            self.faiss_index = faiss.read_index(str(self.index_cache_path))
            
            # Load tickets if available
            if self.tickets_cache_path.exists():
                with open(self.tickets_cache_path, 'rb') as f:
                    self.tickets = pickle.load(f)
            
            logger.info(f"[SUCCESS] Loaded cache successfully:")
            logger.info(f"   [DATA] Tickets: {len(self.tickets)}")
            logger.info(f"   [DATA] Embeddings: {self.embeddings.shape}")
            logger.info(f"   [DATA] FAISS Index: {self.faiss_index.ntotal} vectors")
            
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] Error loading cache: {e}")
            return False
    
    def get_cache_info(self) -> Dict[str, Any]:
        """Get information about cached files"""
        info = {}
        
        for name, path in [
            ("tickets", self.tickets_cache_path),
            ("embeddings", self.embeddings_cache_path), 
            ("faiss_index", self.index_cache_path)
        ]:
            if path.exists():
                size_mb = path.stat().st_size / (1024 * 1024)
                info[name] = {"exists": True, "size_mb": f"{size_mb:.2f}"}
            else:
                info[name] = {"exists": False, "size_mb": "0.00"}
        
        return info
    
    def create_full_pipeline(self, csv_path: str, max_tickets: Optional[int] = None, batch_size: int = 10) -> None:
        """
        Run the complete embedding creation pipeline
        
        Args:
            csv_path: Path to ticket CSV file
            max_tickets: Maximum number of tickets to process
            batch_size: Batch size for embedding creation
        """
        try:
            logger.info("[START] Starting full embedding creation pipeline")
            
            # Step 1: Try to load from cache
            if self.load_cache():
                logger.info("[SUCCESS] Loaded existing cache, skipping embedding creation")
                return
            
            # Step 2: Load tickets from CSV
            self.load_tickets_from_csv(csv_path, max_tickets)
            
            # Step 3: Create embeddings
            self.create_embeddings(batch_size)
            
            # Step 4: Create FAISS index
            self.create_faiss_index()
            
            # Step 5: Save to cache
            self.save_cache()
            
            logger.info("[COMPLETE] Full pipeline completed successfully!")
            
        except Exception as e:
            logger.error(f"[ERROR] Pipeline failed: {e}")
            raise


# No need for unified search, we'll directly append the data in a single cache


def process_multiple_files(creator, file_paths, max_tickets=None, batch_size=8):
    """Process multiple CSV files and combine their embeddings into a single cache
    
    Args:
        creator: The EmbeddingCreator instance
        file_paths: List of file paths to process
        max_tickets: Maximum number of tickets to process from each file
        batch_size: Batch size for API rate limiting
    """
    all_tickets = []
    
    # Process each file and collect all tickets
    for file_path in file_paths:
        logger.info(f"[PROCESS] Processing file: {file_path}")
        
        # Load tickets from this file
        temp_tickets = []
        try:
            # Read CSV file
            df = pd.read_csv(file_path)
            
            # Limit tickets if specified
            if max_tickets:
                df = df.head(max_tickets)
                logger.info(f"[INFO] Limited to {max_tickets} tickets from {file_path}")
            
            # Convert to TicketData objects
            for _, row in df.iterrows():
                # Store raw data for potential future use
                raw_data = row.to_dict()
                
                ticket = TicketData(
                    # Basic fields
                    ticket_number=str(row.get('Number', '')),
                    short_description=str(row.get('Short description', '')),
                    # Description is missing in both CSVs, use additional comments or work notes if available
                    description=str(row.get('Additional comments', '') or row.get('Work notes', '')),
                    resolution=str(row.get('Close notes', '')),
                    priority=str(row.get('Priority', '')),
                    state=str(row.get('State', '')),
                    assignment_group=str(row.get('Assignment group', '')),
                    category=str(row.get('Category', '')),
                    subcategory=str(row.get('Subcategory', '')),
                    caller_id=str(row.get('Requested By', '') or row.get('Created by', '')),
                    resolved_by=str(row.get('Resolved by', '') or row.get('Name', '')),
                    created_at=str(row.get('Created Date', '') or row.get('Created', '')),
                    resolved_at=str(row.get('Resolved Date', '') or row.get('Actual end', '')),
                    
                    # Additional fields from full_data.csv
                    configuration_item=str(row.get('Configuration item', '')),
                    lob=str(row.get('LOB', '')),
                    assigned_to=str(row.get('Assigned to', '')),
                    business_resolve_time=str(row.get('Business resolve time', '')),
                    close_cd=str(row.get('Close CD', '')),
                    linked_problem=str(row.get('Linked Problem No.', '')),
                    
                    # Additional fields from Problem_Data.csv
                    created_by=str(row.get('Created by', '')),
                    related_incidents=str(row.get('Related Incidents', '')),
                    actual_start=str(row.get('Actual start', '')),
                    actual_end=str(row.get('Actual end', '')),
                    activity_due=str(row.get('Activity due', '')),
                    business_duration=str(row.get('Business duration', '')),
                    known_error=str(row.get('Known error', '')),
                    
                    # Store all raw data
                    raw_data=raw_data
                )
                temp_tickets.append(ticket)
            
            logger.info(f"[SUCCESS] Loaded {len(temp_tickets)} tickets from {file_path}")
            all_tickets.extend(temp_tickets)
            
        except Exception as e:
            logger.error(f"[ERROR] Error processing {file_path}: {e}")
            raise
    
    # Set the combined tickets to the creator
    creator.tickets = all_tickets
    
    # Cache the tickets
    creator._cache_tickets()
    
    # Create embeddings for all tickets
    creator.create_embeddings(batch_size)
    
    # Create FAISS index
    creator.create_faiss_index()
    
    # Save to cache
    creator.save_cache()
    
    logger.info(f"[COMPLETE] Processed a total of {len(all_tickets)} tickets from {len(file_paths)} files")

def main():
    """Main function for testing the embedding creator"""
    try:
        # Get the path to the backend directory
        backend_dir = Path(__file__).parent.parent
        
        # Configuration
        INCIDENTS_CSV_PATH = str(backend_dir / "data/full_data.csv")
        PROBLEMS_CSV_PATH = str(backend_dir / "data/Problem_Data.csv")
        CACHE_DIR = str(backend_dir / "cache")
        MAX_TICKETS = None  # Process all tickets
        BATCH_SIZE = 8  # Conservative batch size
        
        # List of files to process
        files_to_process = [INCIDENTS_CSV_PATH, PROBLEMS_CSV_PATH]
        
        # Check if CSV files exist
        missing_files = []
        for file_path in files_to_process:
            if not Path(file_path).exists():
                missing_files.append(file_path)
            
        if missing_files:
            for file in missing_files:
                logger.error(f"[ERROR] CSV file not found: {file}")
            
            logger.info("[INFO] Available data files:")
            data_dir = Path("data")
            if data_dir.exists():
                for file in data_dir.glob("*.csv"):
                    logger.info(f"   [FILE] {file}")
            return
        
        # Create embedding creator with a single cache directory
        creator = EmbeddingCreator(cache_dir=CACHE_DIR)
        
        # Show current cache status
        cache_info = creator.get_cache_info()
        logger.info("[STATUS] Current cache status:")
        for name, info in cache_info.items():
            status = f"[FOUND] {info['size_mb']} MB" if info["exists"] else "[MISSING]"
            logger.info(f"   [CACHE] {name}: {status}")
        
        # Process all files and store in a single cache
        process_multiple_files(
            creator=creator,
            file_paths=files_to_process,
            max_tickets=MAX_TICKETS,
            batch_size=BATCH_SIZE
        )
        
        # Show final cache status
        cache_info = creator.get_cache_info()
        logger.info("[STATUS] Final cache status:")
        for name, info in cache_info.items():
            status = f"[FOUND] {info['size_mb']} MB" if info["exists"] else "[MISSING]"
            logger.info(f"   [CACHE] {name}: {status}")
        
        logger.info("[SUCCESS] Embedding creation completed successfully!")
        
    except Exception as e:
        logger.error(f"[ERROR] Error in main: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
