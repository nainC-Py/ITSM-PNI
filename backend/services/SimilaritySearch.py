import os
import sys
import json

# Add backend directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))  # services dir
backend_dir = os.path.dirname(current_dir)  # backend dir
project_root = os.path.dirname(backend_dir)  # project root
sys.path.insert(0, backend_dir)
sys.path.insert(0, project_root)


from utils.chroma_client import ChromaClient
from config import client
from utils.csv_processor import CsvProcessor
from utils.text_preprocessor import TextPreprocessor
import pandas as pd
from typing import List, Dict, Any
from services.llm_functions import find_similar_incidents
from utils.llm_functions import metadata, llm_query

class SearchService:
    # Define default columns to return in search results
    DEFAULT_COLUMNS = [
        "Number",            # Incident number
        "Created Date",    # Date created
        "Priority",          # Priority level
        "Close notes",            # Current status
        "Assignment group",  # Group assigned
        "Assigned to",       # Individual assigned
        "Linked Problem No."   # Linked problem number
    ]
    
    def __init__(self, csv_file_path=None, chroma_collection_name=None, chroma_persist_dir=None):
        """
        Initialize the SearchService with all necessary components
        
        Args:
            csv_file_path (str, optional): Path to the CSV file with incident data
            chroma_collection_name (str, optional): Name of the ChromaDB collection
            chroma_persist_dir (str, optional): Directory for ChromaDB persistence
        """
        from config import CSV_FILE_PATH, CHROMA_COLLECTION_NAME, CHROMA_PERSIST_DIRECTORY
        
        # Set default values if not provided
        csv_file_path = csv_file_path or CSV_FILE_PATH
        chroma_collection_name = chroma_collection_name or CHROMA_COLLECTION_NAME
        chroma_persist_dir = chroma_persist_dir or CHROMA_PERSIST_DIRECTORY
        
        # Initialize components
        self.csv_processor = CsvProcessor(csv_file_path)
        self.tickets_df = self.csv_processor.get_tickets()
        self.text_preprocessor = TextPreprocessor()
        
        # Initialize ChromaDB client
        self.chroma_client = ChromaClient(
            incident_collection_name=chroma_collection_name,
            persist_directory=chroma_persist_dir
        )
        
        print(f"SearchService initialized with {len(self.tickets_df)} tickets")

    def search_by_incident_number(self, incident_number: str, similarity_threshold: float = 0.70, 
                                fallback_threshold: float = 0.50, top_k: int = 100) -> pd.DataFrame:
        """
        Search for similar incidents based on an incident number
        
        Args:
            incident_number (str): The incident number to search for
            similarity_threshold (float): Primary similarity threshold (default: 0.95)
            fallback_threshold (float): Fallback threshold if no matches found (default: 0.80)
            top_k (int): Maximum number of results to consider (default: 100)
            
        Returns:
            pd.DataFrame: DataFrame containing similar incidents with selected columns and similarity scores
        """
        try:
            # Get the ticket description
            desc = self.csv_processor.get_ticket_description(incident_number)
            if not desc:
                print(f"No description found for incident: {incident_number}")
                return pd.DataFrame()
            
            # Get full ticket metadata
            ticket_row = self.tickets_df[self.tickets_df["Number"] == incident_number]
            if ticket_row.empty:
                print(f"Incident not found: {incident_number}")
                return pd.DataFrame()
            
            row_dict = ticket_row.iloc[0].to_dict()
            
            # Generate enhanced query using metadata and LLM from clean_text.py
            raw_query = metadata(row_dict)
            vector_query = llm_query(raw_query)
            
            # Perform similarity search
            sims = self.chroma_client.find_similar(vector_query, collection_type="ticket", top_k=top_k)
            
            print(f"🔍 ChromaDB returned {len(sims['ids'][0])} results")
            print(f"📊 Distance range: {min(sims['distances'][0]):.2f} - {max(sims['distances'][0]):.2f}")
            
            # Process similarity scores (normalize distance to similarity)
            raw_matches = [
                (tid, max(0, min(1, 1 - (dist / 20))))
                for tid, dist in zip(sims["ids"][0], sims["distances"][0])
                if tid != incident_number
            ]
            
            # Apply similarity thresholds
            filtered_matches = [(tid, sim) for tid, sim in raw_matches if sim >= similarity_threshold]
            
            print(f"✅ After {similarity_threshold} threshold: {len(filtered_matches)} matches")
            
            # Fallback to lower threshold if no high-confidence matches
            if not filtered_matches:
                filtered_matches = [(tid, sim) for tid, sim in raw_matches if sim >= fallback_threshold]
                print(f"⚠️ Using fallback threshold {fallback_threshold}: {len(filtered_matches)} matches")
            
            
            # Create DataFrame with full incident details
            if not filtered_matches:
                print(f"No similar incidents found for {incident_number}")
                return pd.DataFrame()
            
            similar_incident_ids = [match[0] for match in filtered_matches]
            similarity_scores = [match[1] for match in filtered_matches]
            
            # Get full details for similar incidents
            similar_incidents_df = self.tickets_df[self.tickets_df["Number"].isin(similar_incident_ids)].copy()
            
            # Add similarity scores to DataFrame
            score_dict = dict(filtered_matches)
            similar_incidents_df["Similarity_Score"] = similar_incidents_df["Number"].map(score_dict)
            
            # Sort by similarity score
            similar_incidents_df = similar_incidents_df.sort_values("Similarity_Score", ascending=True)
            
            #Use LLM to further refine results based on semantic understanding
            llm_filtered_ids = find_similar_incidents(similar_incidents_df[["Number", "Close notes"]], vector_query)
            
            # Filter the DataFrame to only include incidents identified by the LLM
            if llm_filtered_ids and len(llm_filtered_ids) > 0:
                final_result = similar_incidents_df[similar_incidents_df["Number"].isin(llm_filtered_ids)].copy()
                print(f"Found {len(final_result)} similar incidents for {incident_number} after LLM filtering")
                
                if final_result.empty:
                    print("LLM filtering removed all results. Falling back to vector similarity results.")
                    final_result = similar_incidents_df
            else:
                print("LLM filtering returned no results. Falling back to vector similarity results.")
                final_result = similar_incidents_df
            # Filter to include only the default columns (if they exist in the DataFrame)
            available_columns = [col for col in self.DEFAULT_COLUMNS if col in final_result.columns]
            final_result = final_result[available_columns]
            
            return final_result
            
        except Exception as e:
            print(f"Error searching by incident number {incident_number}: {e}")
            return pd.DataFrame()

    def find_similar_by_description(self, description: str, similarity_threshold: float = 0.95, 
                                  top_k: int = 100) -> pd.DataFrame:
        """
        Find similar incidents using free text description
        
        Args:
            description (str): Free text description to search for
            similarity_threshold (float): Minimum similarity threshold (default: 0.95)
            top_k (int): Maximum number of results to consider (default: 100)
            
        Returns:
            pd.DataFrame: DataFrame containing similar incidents with selected columns and similarity scores
        """
        try:
            if not description or not description.strip():
                print("Empty description provided")
                return pd.DataFrame()
            
            # Preprocess the description
            processed_desc = self.text_preprocessor.preprocess(description.strip())
            
            # Perform similarity search
            inc_matches = self.chroma_client.find_similar(processed_desc, "ticket", top_k=top_k)
            
            # Calculate similarity scores (normalize distance)
            matches_with_scores = [
                (tid, max(0, min(1, 1 - (dist / 40))))
                for tid, dist in zip(inc_matches["ids"][0], inc_matches["distances"][0])
            ]
            
            # Filter by threshold
            filtered_matches = [(tid, sim) for tid, sim in matches_with_scores if sim >= similarity_threshold]
            
            # Sort by similarity score (descending)
            filtered_matches.sort(key=lambda x: x[1], reverse=True)
            
            # Create DataFrame with full incident details
            if not filtered_matches:
                print(f"No similar incidents found for description")
                return pd.DataFrame()
            
            similar_incident_ids = [match[0] for match in filtered_matches]
            similarity_scores = [match[1] for match in filtered_matches]
            
            # Get full details for similar incidents
            similar_incidents_df = self.tickets_df[self.tickets_df["Number"].isin(similar_incident_ids)].copy()
            
            # Add similarity scores to DataFrame
            score_dict = dict(filtered_matches)
            similar_incidents_df["Similarity_Score"] = similar_incidents_df["Number"].map(score_dict)
            
            # Sort by similarity score
            similar_incidents_df = similar_incidents_df.sort_values("Similarity_Score", ascending=False)
            
            # Use LLM to further refine results based on semantic understanding
            llm_filtered_ids = find_similar_incidents(similar_incidents_df[["Number", "Close notes"]], processed_desc)
            
            # Filter the DataFrame to only include incidents identified by the LLM
            if llm_filtered_ids and len(llm_filtered_ids) > 0:
                final_result = similar_incidents_df[similar_incidents_df["Number"].isin(llm_filtered_ids)].copy()
                print(f"Found {len(final_result)} similar incidents for description after LLM filtering")
                
                if final_result.empty:
                    print("LLM filtering removed all results. Falling back to vector similarity results.")
                    final_result = similar_incidents_df
            else:
                print("LLM filtering returned no results. Falling back to vector similarity results.")
                final_result = similar_incidents_df
            
            # Filter to include only the default columns (if they exist in the DataFrame)
            available_columns = [col for col in self.DEFAULT_COLUMNS if col in final_result.columns]
            final_result = final_result[available_columns]
                
            return final_result
            
        except Exception as e:
            print(f"Error searching by description: {e}")
            return pd.DataFrame()
        

if __name__ == "__main__":
    try:
        print("Initializing SearchService...")
        # Example usage
        search_service = SearchService()  # Now SearchService is defined
        print(f"Default columns that will be returned: {search_service.DEFAULT_COLUMNS}")
        
        # Example 1: Search by incident number
        incident_number = input("Enter an incident number to search (or press Enter to skip): ")
        if incident_number:
            print(f"\nSearching for incidents similar to {incident_number}...")
            results_by_number = search_service.search_by_incident_number(incident_number)
            print(f"\nResults by Incident Number (showing {len(results_by_number)} results with {len(results_by_number.columns)} columns):")
            print(results_by_number.head())
        
        # Example 2: Search by description
        description = input("\nEnter a description to search (or press Enter to use default): ")
        if not description:
            description = "Network connectivity issue affecting multiple users"
            print(f"Using default description: '{description}'")
        
        print(f"\nSearching for incidents matching description...")
        results_by_description = search_service.find_similar_by_description(description)
        print(f"\nResults by Description (showing {len(results_by_description)} results with {len(results_by_description.columns)} columns):")
        print(results_by_description.head())
        
    except Exception as e:
        print(f"\nError in example: {e}")
        import traceback
        traceback.print_exc()
