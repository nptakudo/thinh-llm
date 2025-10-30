"""Test chat endpoints."""
import pytest
from fastapi.testclient import TestClient

from app.src.main import app

client = TestClient(app)


def test_chat_endpoint():
    """Test basic chat functionality."""
    request_data = {
        "message": "Hello, I need help with my order",
        "user_region": "singapore"
    }
    
    response = client.post("/api/v1/chat", json=request_data)
    assert response.status_code == 200
    
    data = response.json()
    assert "response" in data
    assert "session_id" in data
    assert "request_id" in data
    assert data["response"].startswith("Echo:")


def test_chat_with_session_id():
    """Test chat with explicit session ID."""
    session_id = "test-session-123"
    request_data = {
        "message": "Follow up question",
        "session_id": session_id,
        "user_region": "dubai"
    }
    
    response = client.post("/api/v1/chat", json=request_data)
    assert response.status_code == 200
    
    data = response.json()
    assert data["session_id"] == session_id


def test_chat_empty_message():
    """Test that empty messages are rejected."""
    request_data = {
        "message": "",
    }
    
    response = client.post("/api/v1/chat", json=request_data)
    assert response.status_code == 422  # Validation error


def test_get_session_history():
    """Test session history retrieval."""
    session_id = "test-session-456"
    
    response = client.get(f"/api/v1/sessions/{session_id}/history")
    assert response.status_code == 200
    
    data = response.json()
    assert data["session_id"] == session_id
    assert "messages" in data
