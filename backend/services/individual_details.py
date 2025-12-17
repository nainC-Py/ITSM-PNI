import os
import sys
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(current_dir))
sys.path.insert(0, project_root)
import logging
from typing import Optional
import pandas as pd
from dotenv import load_dotenv
from backend.config import client, CSV_FILE_PATH

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

# Load environment variables
load_dotenv()

def get_incident_details(inc_number, csv_path=CSV_FILE_PATH) -> Optional[dict]:
    """
    Returns all details of the given incident number from the CSV file.

    Args:
        inc_number (str or int): The incident number to search for.
        csv_path (str): Path to the CSV file.

    Returns:
        dict: Incident details as a dictionary, or None if not found.
    """
    try:
        # Check if the CSV file exists
        if not os.path.exists(csv_path):
            logging.error(f"CSV file not found at path: {csv_path}")
            # Create the directory structure if it doesn't exist
            os.makedirs(os.path.dirname(csv_path), exist_ok=True)
            return None
            
        df = pd.read_csv(csv_path, dtype=str)
        result = df[df['Number'] == str(inc_number)]
        if not result.empty:
            return result.iloc[0].to_dict()
        else:
            return None
    except FileNotFoundError:
        logging.error(f"CSV file not found: {csv_path}")
        # Create the directory structure if it doesn't exist
        os.makedirs(os.path.dirname(csv_path), exist_ok=True)
        return None
    except Exception as e:
        logging.error(f"Error processing incident details: {e}")
        return None

def individual_details_llm(inc_number: str) -> str:
    """
    Uses the LLM to get detailed information about a specific incident.
    
    Args:
        inc_number (str): The incident number to query.
        
    Returns:
        str or dict: Markdown formatted incident details as string on success,
                    or error dictionary if incident not found or LLM fails.
    """
    inc_details = get_incident_details(inc_number)
    if not inc_details:
        logging.error(f"Incident {inc_number} not found.")
        return {"error": f"Incident {inc_number} not found"}

    prompt = f"""You will be provided with the details of an incident. Your task is to present the information in a marked down format.
    Give a detailed description of the incident, including its status, priority, and any other relevant information.
    Along with that analyse the incident details and provide a summary of the incident.

    Here are the details of the incident:
    {inc_details}
    Please provide the response in a structured format with headings and bullet points where appropriate.
    """
    try:
        response = client.invoke(prompt)
        logging.info("LLM Response received successfully.")
        response = response.content
        return response
    except Exception as e:
        logging.error(f"Error invoking LLM: {e}")
        return {"error": f"Failed to get response from LLM: {str(e)}"}

if __name__ == "__main__":
    inc_number = input("Enter Incident Number: ")
    details = individual_details_llm(inc_number)
    if details:
        logging.info("Incident Details:")
        if isinstance(details, dict):
            for key, value in details.items():
                logging.info(f"{key}: {value}")
        else:
            print(details)
    else:
        logging.info("Incident not found.")