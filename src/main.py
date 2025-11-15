# main.py

import pandas as pd
from src.data.csv_processor import load_csv
from src.data.query_engine import parse_query
from src.auth.rbac import check_access
from src.api.gemini_client import send_query
from src.utils.config import load_config

def main():
    # Load configuration
    config = load_config()
    
    # Load CSV data
    data = load_csv(config['DATA_FILE'])
    
    # Example user role and query
    user_role = 'student'  # This would typically come from user authentication
    user_query = "Get all grades for math"

    # Check access based on user role
    if check_access(user_role, user_query):
        # Parse the query using the Gemini API
        structured_query = parse_query(user_query)
        
        # Send the query to the Gemini API and get results
        results = send_query(structured_query)
        
        # Filter results based on the loaded data
        filtered_results = data[data['subject'] == results['subject']]
        
        print(filtered_results)
    else:
        print("Access denied for the requested query.")

if __name__ == "__main__":
    main()