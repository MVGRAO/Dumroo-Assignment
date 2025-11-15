import unittest
from src.auth.rbac import check_access, filter_data
from src.data.csv_processor import load_csv_data

class TestRBAC(unittest.TestCase):

    def setUp(self):
        self.data = load_csv_data('data/sample_data.csv')

    def test_check_access_admin(self):
        user_role = 'admin'
        self.assertTrue(check_access(user_role, 'view'))

    def test_check_access_teacher(self):
        user_role = 'teacher'
        self.assertTrue(check_access(user_role, 'view'))

    def test_check_access_student(self):
        user_role = 'student'
        self.assertFalse(check_access(user_role, 'edit'))

    def test_filter_data_admin(self):
        user_role = 'admin'
        filtered_data = filter_data(self.data, user_role)
        self.assertEqual(len(filtered_data), len(self.data))

    def test_filter_data_teacher(self):
        user_role = 'teacher'
        filtered_data = filter_data(self.data, user_role)
        # Assuming teachers can only see their own classes
        self.assertLess(len(filtered_data), len(self.data))

    def test_filter_data_student(self):
        user_role = 'student'
        filtered_data = filter_data(self.data, user_role)
        # Assuming students can only see their own records
        self.assertLess(len(filtered_data), len(self.data))

if __name__ == '__main__':
    unittest.main()