from requests import Session

class GeminiClient:
    def __init__(self, api_key):
        self.api_key = api_key
        self.session = Session()
        self.session.headers.update({"Authorization": f"Bearer {self.api_key}"})

    def send_query(self, query):
        response = self.session.post("https://api.gemini.com/v1/query", json={"query": query})
        response.raise_for_status()
        return response.json()

    def get_structured_response(self, query):
        raw_response = self.send_query(query)
        # Process the raw response to extract structured data as needed
        structured_data = self.process_response(raw_response)
        return structured_data

    def process_response(self, response):
        # Implement logic to convert the raw response into a structured format
        return response.get("data", [])  # Example of extracting data from the response