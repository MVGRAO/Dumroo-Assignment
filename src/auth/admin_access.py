import json
from typing import List, Dict, Any
import pandas as pd

class AdminAccessControl:
    def __init__(self, admin_assignments_path: str = "data/admin_assignments.json"):
        with open(admin_assignments_path, 'r') as f:
            self.admins = json.load(f)
    
    def get_admin_by_id(self, admin_id: str) -> Dict[str, Any]:
        """Get admin information by ID"""
        for admin in self.admins:
            if admin["admin_id"] == admin_id:
                return admin
        return None
    
    def filter_data_by_admin_scope(self, data: List[Dict], admin_id: str) -> List[Dict]:
        """Filter data based on admin's assigned scope"""
        admin = self.get_admin_by_id(admin_id)
        
        if not admin:
            return []
        
        # Super admin can see everything
        if admin["role"] == "super_admin":
            return data
        
        filtered_data = []
        for record in data:
            # Filter by grade
            if admin["assigned_grades"] and record.get("grade") in admin["assigned_grades"]:
                filtered_data.append(record)
            # Filter by class
            elif admin["assigned_classes"] and record.get("class") in admin["assigned_classes"]:
                filtered_data.append(record)
        
        return filtered_data
    
    def can_access_record(self, admin_id: str, record: Dict) -> bool:
        """Check if admin can access a specific record"""
        admin = self.get_admin_by_id(admin_id)
        
        if not admin:
            return False
        
        if admin["role"] == "super_admin":
            return True
        
        if admin["assigned_grades"] and record.get("grade") in admin["assigned_grades"]:
            return True
        
        if admin["assigned_classes"] and record.get("class") in admin["assigned_classes"]:
            return True
        
        return False
