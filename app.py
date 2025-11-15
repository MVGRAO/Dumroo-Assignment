import streamlit as st
import os
import json
from dotenv import load_dotenv
from llm_query import load_documents_from_json, build_retriever, answer_query

# Load environment variables from .env file
load_dotenv()
GEMINI_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GEMINI_API_KEY:
    st.error("GOOGLE_API_KEY not found in .env file. Please add it.")
    st.stop()

st.set_page_config(page_title="Dumroo Admin Panel - Query Engine", layout="wide")

st.title("Dumroo Admin Panel - AI Query Engine")
st.markdown("Ask questions about student data in plain English")

# Sidebar for configuration
with st.sidebar:
    st.header("Admin Login")
    try:
        with open("data/admin_assignments.json", 'r') as f:
            admins = json.load(f)
        admin_options = {f"{a['admin_name']} ({a['role']})": a['admin_id'] for a in admins}
        selected_admin = st.selectbox("Select Admin", options=list(admin_options.keys()))
        admin_id = admin_options[selected_admin]
        
        # Show admin scope
        admin_info = next(a for a in admins if a['admin_id'] == admin_id)
        st.info(f"**Role:** {admin_info['role']}")
        if admin_info['assigned_grades']:
            st.info(f"**Assigned Grades:** {', '.join(map(str, admin_info['assigned_grades']))}")
        if admin_info['assigned_classes']:
            st.info(f"**Assigned Classes:** {', '.join(admin_info['assigned_classes'])}")
        if admin_info['role'] == 'super_admin':
            st.success("Full access to all data")
    except FileNotFoundError:
        st.warning("Admin assignments file not found. Loading without access control.")
        admin_id = None
    
    st.divider()
    
    # Load data button
    if st.button("Load Student Data", type="primary", use_container_width=True):
        with st.spinner("Loading student data with your access scope..."):
            docs = load_documents_from_json("data/sample_data.json", admin_id=admin_id if 'admin_id' in locals() else None)
            retriever = build_retriever(docs, google_api_key=GEMINI_API_KEY, k=20)
            st.session_state["retriever_ready"] = True
            st.session_state["retriever"] = retriever
            st.session_state["total_records"] = len(docs)
        st.success(f"Loaded {len(docs)} records")

# Main area
col1, col2 = st.columns([2, 1])

with col2:
    st.header("Example Queries")
    st.markdown("""
    **Submission Status:**
    - Which students haven't submitted their homework yet?
    - Show pending submissions in class A
    - List submitted assignments for Grade 8
    
    **Performance:**
    - Show students with quiz scores above 80
    - What's the average quiz score?
    - List students with scores below 50
    
    **Filtered Queries:**
    - Show Grade 9 students who haven't submitted
    - List class B students with high scores
    - Which Grade 8 students have pending submissions?
    """)

with col1:
    # Auto-load data on first run
    if "retriever_ready" not in st.session_state:
        with st.spinner("Loading student data..."):
            try:
                docs = load_documents_from_json("data/sample_data.json", admin_id=admin_id if 'admin_id' in locals() else None)
                retriever = build_retriever(docs, google_api_key=GEMINI_API_KEY, k=20)
                st.session_state["retriever_ready"] = True
                st.session_state["retriever"] = retriever
                st.session_state["total_records"] = len(docs)
                st.success(f"Loaded {len(docs)} student records based on your access scope")
            except Exception as e:
                st.error(f"Error loading data: {str(e)}")
    
    # Query interface
    if st.session_state.get("retriever_ready"):
        st.header("Ask a Question")
        
        # Show total accessible records
        if "total_records" in st.session_state:
            st.caption(f"You have access to {st.session_state['total_records']} student records")
        
        q = st.text_input(
            "Enter your question in plain English:",
            placeholder="e.g., Which students haven't submitted their homework yet?",
            key="query_input"
        )
        
        col_btn1, col_btn2 = st.columns([1, 5])
        with col_btn1:
            run_query = st.button("Ask", type="primary")
        
        if run_query and q:
            with st.spinner("Analyzing data..."):
                res = answer_query(q, st.session_state["retriever"], google_api_key=GEMINI_API_KEY)
            
            st.divider()
            st.subheader("Answer")
            st.markdown(res["answer"])
            
            if res["count"] > 0:
                st.caption(f"Based on {res['count']} matching records")
                
                with st.expander("View Retrieved Records", expanded=False):
                    for i, doc in enumerate(res["documents"][:10]):  # Show max 10
                        st.markdown(f"**Record {i+1}**")
                        # Parse and display metadata nicely
                        metadata = doc.metadata
                        cols = st.columns(4)
                        if "student_name" in metadata:
                            cols[0].metric("Student", metadata["student_name"])
                        if "grade" in metadata:
                            cols[1].metric("Grade", metadata["grade"])
                        if "class" in metadata:
                            cols[2].metric("Class", metadata["class"])
                        if "submission_status" in metadata:
                            status = metadata["submission_status"]
                            cols[3].metric("Status", status.title())
                        
                        col_a, col_b = st.columns(2)
                        if "quiz_score" in metadata:
                            col_a.metric("Quiz Score", f"{metadata['quiz_score']}/100")
                        if "date" in metadata:
                            col_b.metric("Date", metadata["date"])
                        st.divider()
            else:
                st.warning("No matching records found in your accessible scope.")
        elif run_query:
            st.warning("Please enter a question first.")
