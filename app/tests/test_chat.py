"""
Unit tests for chat endpoints
"""
import pytest
from fastapi.testclient import TestClient
from app.src.main import app

client = TestClient(app)


def test_chat_endpoint():
    """Test chat endpoint with basic message"""
    payload = {
        "message": "Hello, I need help",
        "user_region": "singapore"
    }
    
    response = client.post("/api/v1/chat", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert "message" in data
    assert "session_id" in data
    assert "latency_ms" in data
    assert data["latency_ms"] > 0


def test_chat_with_session_id():
    """Test chat endpoint with existing session ID"""
    session_id = "test-session-123"
    payload = {
        "message": "What's my order status?",
        "session_id": session_id,
        "user_region": "dubai"
    }
    
    response = client.post("/api/v1/chat", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["session_id"] == session_id


def test_chat_missing_message():
    """Test chat endpoint with missing message"""
    payload = {
        "user_region": "singapore"
    }
    
    response = client.post("/api/v1/chat", json=payload)
    assert response.status_code == 422  # Validation error


def test_get_chat_history():
    """Test chat history endpoint"""
    session_id = "test-session-456"
    
    response = client.get(f"/api/v1/chat/history/{session_id}")
    assert response.status_code == 200
    
    data = response.json()
    assert "session_id" in data
    assert data["session_id"] == session_id
