import os
import sys
import logging

# Fix Python path for imports - more robust approach
current_dir = os.path.dirname(os.path.abspath(__file__))  # backend dir
project_root = os.path.dirname(current_dir)  # project root
sys.path.insert(0, current_dir)  # Add backend directory to path
sys.path.insert(0, project_root)  # Add project root to path

import json
from typing import Dict, Any, Optional

# Import necessary modules with try/except fallbacks for flexibility
try:
    # Try relative imports first
    from utils.intent import intent
    from utils.llm_functions import summary
    from services.SimilaritySearch import SearchService
    from services.individual_details import individual_details_llm
    from services.linked_inc import get_linked_incidents, problem_details_llm
    from services.RAG import ChatHistoryModel
except ImportError as e:
    # Fall back to absolute imports
    print(f"Error with relative imports: {e}")
    print("Trying absolute imports as fallback...")
    from backend.utils.intent import intent
    from backend.utils.llm_functions import summary
    from backend.services.SimilaritySearch import SearchService
    from backend.services.individual_details import individual_details_llm
    from backend.services.linked_inc import get_linked_incidents, problem_details_llm
    from backend.services.RAG import ChatHistoryModel

from utils.csv_processor import CsvProcessor
from config import CSV_FILE_PATH, Problem_CSV_FILE_PATH
# from utils.rag_engine import RAGEngine

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

class ITSMOrchestrator:
    """Main orchestrator for ITSM queries."""

    def __init__(self):
        logging.info("🔧 Initializing ITSM Orchestrator...")
        # Initialise similarity search service
        self.search_service = SearchService()
        # CSV processors for tickets and problems
        self.csv_processor = CsvProcessor(CSV_FILE_PATH, Problem_CSV_FILE_PATH)
        self.tickets_df = self.csv_processor.get_tickets()
        self.problems_df = self.csv_processor.get_problems()
        
        # Initialise RAG model - create once to avoid recreating the vector store each time
        self.rag_model = ChatHistoryModel()
        # Use absolute path for the FAISS index
        self.faiss_index_path = os.path.join(project_root, "faiss_index")
        logging.info(f"Using FAISS index at: {self.faiss_index_path}")
        logging.info("✅ ITSM Orchestrator ready!")

    def process_query(self, query: str) -> Dict[str, Any]:
        """
        Process a user query using intent detection.
        """
        try:
            logging.info(f"📝 Processing query: '{query}'")
            # Determine intent and return_type
            intent_result = intent(query)
            if not intent_result:
                return {
                    "status": "error",
                    "answer": "Failed to determine intent.",
                    "return_type": "text"
                }
            func_name = intent_result.get("intent", "rag_query")
            logging.info(f"🧠 Detected intent: {func_name}")
            # Delegate to the appropriate function
            if func_name == "find_similarinc":
                return self.find_similarinc(intent_result)
            elif func_name == "find_similardescription":
                return self.find_similardescription(intent_result)
            elif func_name == "find_linkedinc":
                return self.find_linkedinc(intent_result)
            elif func_name == "incident_details":
                return self.incident_details(intent_result)
            elif func_name == "rag_query":
                return self.rag_query(intent_result, query)
            else:
                return self.no_intent(query)
        except Exception as exc:
            logging.error(f"❌ Error processing query: {exc}")
            return {
                "status": "error",
                "answer": f"Error processing query: {str(exc)}",
                "return_type": "text"
            }

    # ------------------------------------------------------------------
    # Handler functions
    # ------------------------------------------------------------------

    def _format_csv(self, df) -> str:
        """
        Convert a DataFrame into a CSV string for return to the frontend.
        """
        if df is None or df.empty:
            return "No data found"
        return df.to_csv(index=False)





    def find_similarinc(self, intent_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Find incidents similar to a given incident number.
        Return types: both markdown and csv
        """
        # Extract parameters from intent_result
        params = intent_result.get("params", {})
        incident_number = params.get("incident_number")
        
        # Always include both markdown and csv for this function
        return_type = "markdown_and_csv"
            
        if not incident_number:
            return {
                "status": "error",
                "answer": "No incident number provided.",
                "return_type": "text"  # Error messages are always text
            }
            
        logging.info(f"Finding incidents similar to {incident_number}...")
        try:
            df = self.search_service.search_by_incident_number(incident_number)
            if df.empty:
                answer = f"No similar incidents found for {incident_number}."
                return {
                    "status": "success",
                    "answer": answer,
                    "return_type": "text"
                }
            count = len(df)
            count_message = f"Found {count} incidents similar to {incident_number}."
            incident_details = self.csv_processor.getincident_details(incident_number)
            answer = summary(incident_details)
            # Always include CSV data for this function
            csv_data = self._format_csv(df)
            return {
                "status": "success",
                "answer": answer,
                "count_message": count_message,
                "csv": csv_data,
                "return_type": return_type
            }
        except Exception as exc:
            logging.error(f"Error finding similar incidents: {exc}")
            return {
                "status": "error",
                "answer": f"Error finding similar incidents: {str(exc)}",
                "return_type": return_type
            }






    def find_similardescription(self, intent_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Find incidents similar to a free‑text description.
        Return type: csv only
        """
        # Extract parameters from intent_result
        params = intent_result.get("params", {})
        description = params.get("description")
        
        # For this function, return type is always csv
        return_type = "csv"
        
        if not description:
            return {
                "status": "error",
                "answer": "No description provided.",
                "return_type": return_type
            }
            
        logging.info(f"🔍 Finding incidents similar to description: '{description}'...")
        try:
            df = self.search_service.find_similar_by_description(description)
            if df.empty:
                answer = "No similar incidents found for the given description."
                return {
                    "status": "success",
                    "answer": answer,
                    "return_type": return_type
                }
            count = len(df)
            answer = f"Found {count} incidents matching the description."
            
            # Always return CSV for this function
            csv_data = self._format_csv(df)
            return {
                "status": "success",
                "answer": answer,
                "csv": csv_data,
                "return_type": return_type
            }
        except Exception as exc:
            logging.error(f"Error finding incidents by description: {exc}")
            return {
                "status": "error",
                "answer": f"Error finding incidents by description: {str(exc)}",
                "return_type": return_type
            }





    def find_linkedinc(self, intent_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Find incidents linked to a specific problem record.
        Return types: both markdown and csv
        """
        # Extract parameters from intent_result
        params = intent_result.get("params", {})
        problem_number = params.get("problem_number")
        
        # Always include both markdown and csv for this function
        return_type = "markdown_and_csv"
            
        if not problem_number:
            return {
                "status": "error",
                "answer": "No problem number provided.",
                "return_type": "text"  # Error messages are always text
            }
            
        logging.info(f"🔍 Finding incidents linked to problem {problem_number}...")
        try:
            answer = problem_details_llm(problem_number)
            if not answer:
                return {
                    "status": "error",
                    "answer": f"Problem {problem_number} not found.",
                    "return_type": "text"
                }
            linked_incidents = get_linked_incidents(problem_number, csv_path=CSV_FILE_PATH)
            if linked_incidents is None:
                count_message = f"No incidents found linked to problem {problem_number}."
                return {
                    "status": "success",
                    "count_message": count_message,
                    "csv": None,  # No CSV data if no incidents found
                    "answer": answer,
                    "return_type": "text"
                }
            count = len(linked_incidents)
            count_message = f"Found {count} incidents linked to problem {problem_number}."
            # Always include CSV data for this function
            csv_data = self._format_csv(linked_incidents)
            return {
                "status": "success",
                "answer": answer,
                "count_message": count_message,
                "csv": csv_data,
                "return_type": return_type
            }
        except Exception as exc:
            logging.error(f"Error finding linked incidents: {exc}")
            return {
                "status": "error",
                "answer": f"Error finding linked incidents: {str(exc)}",
                "return_type": return_type
            }





    def incident_details(self, intent_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Retrieve detailed information about a specific incident.
        Return types: markdown for successful responses, text for errors
        """
        # Extract parameters from intent_result
        params = intent_result.get("params", {})
        incident_number = params.get("incident_number")
        
        # Always include both markdown and csv for this function
        return_type = "markdown"
            
        if not incident_number:
            return {
                "status": "error",
                "answer": "No incident number provided.",
                "return_type": "text"  # Error messages are always text
            }
            
        logging.info(f"🔍 Getting details for incident {incident_number}...")
        try:
            answer = individual_details_llm(incident_number)
            
            # Check if answer is None, empty, or an error dictionary
            if not answer or (isinstance(answer, dict) and "error" in answer):
                error_msg = f"Incident {incident_number} not found."
                if isinstance(answer, dict) and "error" in answer:
                    error_msg = answer["error"]
                
                return {
                    "status": "error",
                    "answer": error_msg,
                    "return_type": "text"
                }
                
            return {
                "status": "success",
                "answer": answer,
                "return_type": return_type
            }
        except Exception as exc:
            logging.error(f"Error retrieving incident details: {exc}")
            return {
                "status": "error",
                "answer": f"Error retrieving incident details: {str(exc)}",
                "return_type": "text"
            }
        





    def rag_query(self, intent_result: Dict[str, Any], query: str) -> Dict[str, Any]:
        """
        Handle general ITSM queries using the RAG engine.
        Return type: markdown only
        """
        # For RAG queries, return type is always markdown
        return_type = "markdown"
        
        logging.info(f"🤖 Processing RAG query: '{query}'...")
        try:
            # Initialize the RAG model if it's not ready yet
            if not hasattr(self.rag_model, 'rag_chain') or self.rag_model.rag_chain is None:
                logging.info("🔧 Setting up RAG chain for the first time...")
                self.rag_model.setup_rag_chain_from_csv(CSV_FILE_PATH, index_path=self.faiss_index_path)
                logging.info("✅ RAG chain setup complete!")
            
            # Get answer using the existing RAG model
            answer = self.rag_model.get_data(query)
            # Always return markdown for RAG queries
            return {
                "status": "success",
                "answer": answer,
                "return_type": return_type
            }
        except AttributeError as exc:
            # Handle Pydantic v2 field access errors
            logging.error(f"AttributeError in RAG query (likely Pydantic issue): {exc}", exc_info=True)
            return {
                "status": "error",
                "answer": f"I encountered a technical issue processing your question. Please try rephrasing your query or contact support if the issue persists.",
                "return_type": return_type
            }
        except Exception as exc:
            # Log full traceback for debugging
            logging.error(f"Error processing RAG query: {type(exc).__name__}: {exc}", exc_info=True)
            error_msg = f"Error: {type(exc).__name__}"
            if str(exc) and str(exc) != "__fields_set__":
                error_msg = f"{error_msg}: {str(exc)}"
            return {
                "status": "error",
                "answer": error_msg,
                "return_type": return_type
            }






    def no_intent(self, query: str) -> Dict[str, Any]:
        """
        Fallback handler when no specific intent is detected.
        Return type: text only
        """
        # For no intent, return type is always text
        return_type = "text"
        
        logging.info(f"❓ No clear intent for query: '{query}'...")
        suggestions = [
            "Try asking about a specific incident number (e.g., 'Show me details of INC12345').",
            "Search for similar incidents by description (e.g., 'Find incidents about network issues').",
            "Look up incidents linked to a problem (e.g., 'Show incidents linked to PRB12345').",
            "Ask specific questions about incident management processes."
        ]
        answer = (
            "I'm sorry, I couldn't determine the intent of your query. "
            "Here are a few ways you can ask questions:\n- " + "\n- ".join(suggestions)
        )
        return {
            "status": "info",
            "answer": answer,
            "return_type": return_type
        }


def process_query(query: str) -> Dict[str, Any]:
    """
    Convenience wrapper around the orchestrator's ``process_query`` method.
    """
    orchestrator = ITSMOrchestrator()
    return orchestrator.process_query(query)


if __name__ == "__main__":
    orchestrator = ITSMOrchestrator()
    while True:
        try:
            user_query = input("Enter your query (or 'exit' to quit): ")
            if user_query.lower() in {"exit", "quit", "q"}:
                break
            result = orchestrator.process_query(user_query)
            print(json.dumps(result, indent=2))
        except KeyboardInterrupt:
            break
