import pandas as pd
import os
import sys

# Add the parent directory to the path to import from backend
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import CSV_FILE_PATH, Problem_CSV_FILE_PATH
def create_enriched_csv(
    incident_csv_path: str,
    problem_csv_path: str,
    output_csv_path: str,
    incident_linking_col: str,
    problem_id_col: str
) -> str:
    """
    Reads incident and problem CSVs, joins them, and saves the result to a new CSV.

    Args:
        incident_csv_path (str): The file path for the incidents CSV.
        problem_csv_path (str): The file path for the problems CSV.
        output_csv_path (str): The file path where the new, merged CSV will be saved.
        incident_linking_col (str): The name of the column in the incident CSV that
                                    contains the problem number to link on.
        problem_id_col (str): The name of the ID column in the problem CSV.

    Returns:
        str: The file path of the newly created enriched CSV.
    """
    try:
        # Check if files exist before loading
        if not os.path.exists(incident_csv_path):
            raise FileNotFoundError(f"Incident file not found at: {incident_csv_path}")
            
        if not os.path.exists(problem_csv_path):
            raise FileNotFoundError(f"Problem file not found at: {problem_csv_path}")
            
        # Load the datasets
        incidents_df = pd.read_csv(incident_csv_path)
        problems_df = pd.read_csv(problem_csv_path)
        print(f"✅ Loaded {len(incidents_df)} incidents and {len(problems_df)} problems.")

        # Verify that the linking columns exist in the dataframes
        if incident_linking_col not in incidents_df.columns:
            print(f"❌ Error: The linking column '{incident_linking_col}' was not found in the incidents dataframe.")
            print(f"Available columns: {list(incidents_df.columns)}")
            raise KeyError(f"Missing column: {incident_linking_col}")
            
        if problem_id_col not in problems_df.columns:
            print(f"❌ Error: The ID column '{problem_id_col}' was not found in the problems dataframe.")
            print(f"Available columns: {list(problems_df.columns)}")
            raise KeyError(f"Missing column: {problem_id_col}")
        
        # Ensure linking columns are of the same type (string) to avoid join errors
        incidents_df[incident_linking_col] = incidents_df[incident_linking_col].astype(str)
        problems_df[problem_id_col] = problems_df[problem_id_col].astype(str)

        # Perform the left join
        enriched_df = pd.merge(
            incidents_df,
            problems_df,
            left_on=incident_linking_col,
            right_on=problem_id_col,
            how='left',
            suffixes=('_inc', '_prob')  # Add suffixes to distinguish overlapping column names
        )
        print(f"🔗 Successfully joined dataframes. New dataframe has {len(enriched_df)} rows.")

        # Replace potential NaN values from the join with a clear string
        enriched_df.fillna("N/A", inplace=True)

        # Save the final dataframe to a new CSV file
        enriched_df.to_csv(output_csv_path, index=False)
        print(f"💾 Enriched data successfully saved to: {output_csv_path}")

        return output_csv_path

    except FileNotFoundError as e:
        print(f"❌ Error: File not found - {e}")
        return ""
    except KeyError as e:
        print(f"❌ Error: A specified column was not found - {e}")
        return ""
    except Exception as e:
        print(f"❌ An unexpected error occurred: {e}")
        return ""

# --- Example Usage ---
if __name__ == '__main__':
    # Use file paths from config
    INCIDENT_FILE = CSV_FILE_PATH  # Using the path from config
    PROBLEM_FILE = Problem_CSV_FILE_PATH  # Using the path from config
    
    # Create output path based on the backend directory structure
    BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    OUTPUT_FILE = os.path.join(BACKEND_DIR, 'data', 'enriched_incidents.csv')
    
    # Make sure the output directory exists
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    
    INCIDENT_LINK_COL = 'Linked Problem No.'  # The column in incidents.csv with the problem ID
    PROBLEM_ID_COL = 'Number'  # The main ID column in problems.csv



    # Show the file paths being used
    print(f"Using the following file paths:")
    print(f"Incident file: {INCIDENT_FILE}")
    print(f"Problem file: {PROBLEM_FILE}")
    print(f"Output file: {OUTPUT_FILE}")
    print(f"Linking column: {INCIDENT_LINK_COL}")
    print(f"Problem ID column: {PROBLEM_ID_COL}")
    
    # Run the function
    new_file_path = create_enriched_csv(
        incident_csv_path=INCIDENT_FILE,
        problem_csv_path=PROBLEM_FILE,
        output_csv_path=OUTPUT_FILE,
        incident_linking_col=INCIDENT_LINK_COL,
        problem_id_col=PROBLEM_ID_COL
    )

    if new_file_path:
        print("\n--- Verification ---")
        # Read the newly created file to show the result
        final_df = pd.read_csv(new_file_path)
        print(final_df.head())