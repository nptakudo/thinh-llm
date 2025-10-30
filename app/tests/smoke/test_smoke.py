"""
Smoke tests for deployed application
Run these tests against a live deployment to verify basic functionality
"""
import pytest
import os
import requests


@pytest.fixture
def base_url():
    """Get base URL from environment or use default"""
    return os.getenv("API_BASE_URL", "http://localhost:8000")


def test_api_is_accessible(base_url):
    """Test that the API is accessible"""
    response = requests.get(f"{base_url}/", timeout=10)
    assert response.status_code == 200


def test_health_endpoint(base_url):
    """Test health endpoint"""
    response = requests.get(f"{base_url}/api/v1/health", timeout=10)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_chat_endpoint(base_url):
    """Test chat endpoint with sample message"""
    payload = {
        "message": "Hello, I need help with my order",
        "user_region": "singapore"
    }
    
    response = requests.post(
        f"{base_url}/api/v1/chat",
        json=payload,
        timeout=30
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "session_id" in data
