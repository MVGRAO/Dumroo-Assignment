from api.gemini_client import query_gemini_api
from auth.rbac import check_user_role
import pandas as pd

class QueryEngine:
    def __init__(self, csv_file, user_role):
        self.data = pd.read_csv(csv_file)
        self.user_role = user_role

    def parse_query(self, natural_language_query):
        structured_query = query_gemini_api(natural_language_query)
        return structured_query

    def filter_data(self, structured_query):
        if not check_user_role(self.user_role, structured_query):
            raise PermissionError("User does not have access to this data.")
        
        filtered_data = self.data.query(structured_query)
        return filtered_data

    def execute_query(self, natural_language_query):
        structured_query = self.parse_query(natural_language_query)
        return self.filter_data(structured_query)