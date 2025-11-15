import unittest
from src.data.query_engine import QueryEngine
from src.auth.rbac import RBAC

class TestQueryEngine(unittest.TestCase):

    def setUp(self):
        self.query_engine = QueryEngine()
        self.rbac = RBAC()

    def test_parse_query(self):
        query = "Get all students with grade A"
        expected_output = {"grade": "A"}
        self.assertEqual(self.query_engine.parse_query(query), expected_output)

    def test_role_based_access(self):
        user_role = "teacher"
        data = [{"name": "John Doe", "grade": "A"}, {"name": "Jane Smith", "grade": "B"}]
        filtered_data = self.rbac.filter_data(user_role, data)
        self.assertEqual(len(filtered_data), 2)  # Assuming teachers can see all data

    def test_invalid_query(self):
        query = "Invalid query format"
        with self.assertRaises(ValueError):
            self.query_engine.parse_query(query)

if __name__ == '__main__':
    unittest.main()