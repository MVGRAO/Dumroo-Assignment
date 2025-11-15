import unittest
from src.api.gemini_client import send_query_to_gemini, parse_gemini_response

class TestGeminiClient(unittest.TestCase):

    def test_send_query_to_gemini(self):
        query = "What is the average grade of students in class A?"
        response = send_query_to_gemini(query)
        self.assertIsNotNone(response)
        self.assertIn('average_grade', response)

    def test_parse_gemini_response(self):
        response = {
            'average_grade': 85,
            'class': 'A'
        }
        parsed_data = parse_gemini_response(response)
        self.assertEqual(parsed_data['average_grade'], 85)
        self.assertEqual(parsed_data['class'], 'A')

if __name__ == '__main__':
    unittest.main()