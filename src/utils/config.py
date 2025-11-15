import os

class Config:
    def __init__(self):
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        self.csv_file_path = os.getenv("CSV_FILE_PATH", "data/sample_data.csv")
        self.default_role = os.getenv("DEFAULT_ROLE", "user")

    def validate(self):
        if not self.gemini_api_key:
            raise ValueError("GEMINI_API_KEY is not set in the environment variables.")
        if not os.path.exists(self.csv_file_path):
            raise ValueError(f"CSV file not found at the specified path: {self.csv_file_path}")