import os
import sys
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(current_dir))
sys.path.insert(0, project_root)
import logging
from typing import Optional
import pandas as pd
from dotenv import load_dotenv
from backend.config import client, CSV_FILE_PATH, Problem_CSV_FILE_PATH

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

# Load environment variables
load_dotenv()

def get_linked_incidents(prb_number, csv_path = CSV_FILE_PATH) -> Optional[pd.DataFrame]:
    """
    Returns all incidents linked to the given problem record number from the CSV file.

    Args:
        prb_number (str or int): The problem record number to search for.
        csv_path (str): Path to the CSV file.

    Returns:
        pd.DataFrame: DataFrame containing linked incidents, or None if not found.
    """
    try:
        df = pd.read_csv(csv_path, dtype=str)
        result = df[df['Linked Problem No.'] == str(prb_number)]
        if not result.empty:
            return result[['Number','Created Date', 'Priority', 'Close notes', 'Assignment group', 'Assigned to']]
        else:
            return None
    except Exception as e:
        logging.error(f"Error: {e}")
        return None

def problem_details(prb_number: str, csv_path: str = Problem_CSV_FILE_PATH) -> Optional[dict]:
    """
    Returns all details of the given problem record number from the CSV file.

    Args:
        prb_number (str or int): The problem record number to search for.
        csv_path (str): Path to the CSV file.

    Returns:
        dict: Problem details as a dictionary, or None if not found.
    """
    try:
        df = pd.read_csv(csv_path, dtype=str)
        result = df[df['Number'] == str(prb_number)]
        if not result.empty:
            return result.iloc[0].to_dict()
        else:
            return None
    except Exception as e:
        logging.error(f"Error: {e}")
        return None
    
def problem_details_llm(prb_number: str)-> Optional[str]:
    """    Uses the LLM to get detailed information about a specific incident.
    Args:
        inc_number (str): The incident number to query.
    Returns:
        dict: The response from the LLM containing incident details.
    """
    prb_details = problem_details(prb_number)
    if not prb_details:
        logging.error(f"Problem {prb_number} not found.")
        return {"error": "Problem not found"}

    prompt = f"""You will be provided with the details of a problem record. Your task is to present the information in a marked down format.
    Give a detailed description of the problem, including its status, priority, and any other relevant information.
    Along with that analyse the problem details and provide a summary of the problem including Impact Analysis, Recommendations.
    If some field's information or data is missing or not available or not provided do not include it in the response.
    For Business Duration,include number of days, hours, and minutes.
    Here are the details of the problem:
    {prb_details}
    Please provide the response in a structured format with headings and bullet points where appropriate.
    """
    try:
        response = client.invoke(prompt)
        logging.info("LLM Response received successfully.")
        response = response.content
        return response
    except Exception as e:
        logging.error(f"Error invoking LLM: {e}")
        return {"error": "Failed to get response from LLM"}
    
if __name__ == "__main__":
    prb_number = input("Enter Problem Record Number: ")
    details, linked_inc = problem_details_llm(prb_number)
    if details:
        logging.info("Problem Details:")
        if isinstance(details, dict):
            for key, value in details.items():
                logging.info(f"{key}: {value}")
        else:
            print(details)
    
    if linked_inc is not None:
        logging.info("Linked Incidents:")
        print(linked_inc)
    else:
        logging.info("No linked incidents found.")