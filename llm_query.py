import os
import pandas as pd
import json
from typing import List, Dict, Any
import google.generativeai as genai
from datetime import datetime, timedelta

class Document:
    def __init__(self, page_content: str, metadata: dict = None):
        self.page_content = page_content
        self.metadata = metadata or {}

# Load JSON data
def load_documents_from_json(path: str, admin_id: str = None) -> List[Document]:
    """Load JSON data and optionally filter by admin scope"""
    with open(path, 'r') as f:
        data = json.load(f)
    
    # Apply admin filtering if admin_id is provided
    if admin_id:
        from src.auth.admin_access import AdminAccessControl
        access_control = AdminAccessControl()
        data = access_control.filter_data_by_admin_scope(data, admin_id)
    
    docs = []
    for idx, record in enumerate(data):
        # Create readable content
        content_parts = []
        for key, value in record.items():
            content_parts.append(f"{key}: {value}")
        content = " | ".join(content_parts)
        
        metadata = {"row_index": idx, **record}
        docs.append(Document(page_content=content, metadata=metadata))
    
    return docs

# Load CSV and convert to Documents. Concatenate specified text columns per row.
def load_documents_from_csv(path: str, text_columns: List[str] = None, id_column: str = None, admin_id: str = None) -> List[Document]:
    df = pd.read_csv(path)
    
    # Apply admin filtering if admin_id is provided
    if admin_id:
        from src.auth.admin_access import AdminAccessControl
        access_control = AdminAccessControl()
        data = df.to_dict('records')
        filtered_data = access_control.filter_data_by_admin_scope(data, admin_id)
        df = pd.DataFrame(filtered_data)
    
    if text_columns is None:
        # default: use all object columns
        text_columns = df.select_dtypes(include=["object"]).columns.tolist()
    docs = []
    for idx, row in df.iterrows():
        texts = []
        for c in text_columns:
            val = row.get(c, "")
            if pd.notna(val):
                texts.append(f"{c}: {str(val)}")
        content = " | ".join(texts).strip()
        metadata = {"row_index": idx}
        if id_column and id_column in row:
            metadata["id"] = row[id_column]
        # Add all columns to metadata for filtering
        for col in df.columns:
            if pd.notna(row[col]):
                metadata[col] = row[col]
        docs.append(Document(page_content=content, metadata=metadata))
    return docs

# Simple keyword-based retriever (no embeddings needed)
def build_retriever(documents: List[Document], google_api_key: str = None, k: int = 10):
    if google_api_key:
        os.environ["GOOGLE_API_KEY"] = google_api_key
        genai.configure(api_key=google_api_key)
    # Return documents and config
    return {
        "documents": documents,
        "k": k
    }

# Enhanced search function with better filtering
def _search_documents(query: str, documents: List[Document], k: int = 10) -> List[Document]:
    query_lower = query.lower()
    
    # Extract potential filters from query
    filters = {}
    if "pending" in query_lower or "not submitted" in query_lower or "haven't submitted" in query_lower:
        filters["submission_status"] = "pending"
    elif "submitted" in query_lower:
        filters["submission_status"] = "submitted"
    
    # Grade filters
    for grade in range(6, 10):
        if f"grade {grade}" in query_lower or f"grade{grade}" in query_lower:
            filters["grade"] = grade
            break
    
    # Class filters
    for cls in ["A", "B", "C"]:
        if f"class {cls}" in query_lower or f"class{cls}" in query_lower:
            filters["class"] = cls
            break
    
    # Apply filters
    filtered_docs = documents
    for filter_key, filter_value in filters.items():
        filtered_docs = [doc for doc in filtered_docs if doc.metadata.get(filter_key) == filter_value]
    
    # If no filters matched or we want more context, do keyword search
    if not filters or len(filtered_docs) < k:
        scored_docs = []
        docs_to_search = filtered_docs if filters else documents
        
        for doc in docs_to_search:
            content_lower = doc.page_content.lower()
            # Simple keyword matching score
            score = sum(1 for word in query_lower.split() if word in content_lower)
            if score > 0 or filters:  # Include all filtered docs even with score 0
                scored_docs.append((score, doc))
        
        # Sort by score and return top k
        scored_docs.sort(reverse=True, key=lambda x: x[0])
        return [doc for _, doc in scored_docs[:k]]
    
    return filtered_docs[:k]

# Ask a question: returns Gemini LLM answer and the raw retrieved docs
def answer_query(question: str, retriever: Dict[str, Any], google_api_key: str = None, llm_temperature: float = 0.0) -> Dict[str, Any]:
    if google_api_key:
        os.environ["GOOGLE_API_KEY"] = google_api_key
        genai.configure(api_key=google_api_key)
    
    documents = retriever["documents"]
    k = retriever["k"]
    
    # Search for relevant documents
    relevant_docs = _search_documents(question, documents, k)
    
    if not relevant_docs:
        return {
            "answer": "No relevant documents found for your query based on your access scope.",
            "documents": [],
            "count": 0
        }
    
    # Build context from retrieved documents
    context = "\n\n".join([f"Record {i+1}:\n{doc.page_content}" for i, doc in enumerate(relevant_docs)])
    
    # Create prompt for Gemini with educational context
    prompt = f"""You are an AI assistant for the Dumroo Admin Panel. You help administrators analyze student data.

Based on the following student records, please answer the question clearly and concisely.
If the question asks for a list, provide it in a structured format.
If the question asks for statistics, calculate and present them clearly.

Student Records:
{context}

Question: {question}

Answer (be specific and include relevant student names, grades, classes when applicable):"""
    
    # Use Gemini to generate answer
    model = genai.GenerativeModel('gemini-2.5-flash')
    response = model.generate_content(prompt)
    
    return {
        "answer": response.text,
        "documents": relevant_docs,
        "count": len(relevant_docs)
    }
