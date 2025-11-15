# Dumroo Admin Panel - AI Query Engine

An AI-powered query system that allows administrators to ask questions about student data in plain English, with built-in role-based access control.

## Quick Setup

1. **Clone and install dependencies:**
   ```bash
   git clone https://github.com/yourusername/gemini-query-engine.git
   cd gemini-query-engine
   pip install -r requirements.txt
   ```

2. **Add your Gemini API key** in `app.py`:
   ```python
   GEMINI_API_KEY = "YOUR_API_KEY_HERE"  # Replace with your actual key
   ```

3. **Run the app:**
   ```bash
   streamlit run app.py
   ```

## Example Queries

Try asking questions like:

1. **"Which students haven't submitted their homework yet?"**
   - Returns list of students with pending submissions

2. **"Show me students with quiz scores above 80"**
   - Filters high-performing students based on scores

3. **"List Grade 8 students in class A who haven't submitted"**
   - Combines multiple filters (grade, class, submission status)

## Features

- Natural language queries in plain English
- Role-based access control (admins see only their assigned data)
- Optimized for student performance and submission tracking

## Admin Roles

Configure admin access in `data/admin_assignments.json`:
- **Grade Admin**: Access specific grades (e.g., Grade 8-9)
- **Class Admin**: Access specific classes (e.g., Class A-B)
- **Super Admin**: Full access to all data

## License
MIT License