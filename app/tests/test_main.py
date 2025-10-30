"""
Unit tests for main application
"""
import pytest
from fastapi.testclient import TestClient
from app.src.main import app

client = TestClient(app)


def test_root_endpoint():
    """Test root endpoint returns correct response"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Customer Support Chatbot API"
    assert data["version"] == "0.1.0"
    assert "status" in data
    assert "environment" in data


def test_health_check():
    """Test health check endpoint"""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "checks" in data
    assert "environment" in data


def test_liveness_probe():
    """Test Kubernetes liveness probe"""
    response = client.get("/api/v1/health/liveness")
    assert response.status_code == 200


def test_readiness_probe():
    """Test Kubernetes readiness probe"""
    response = client.get("/api/v1/health/readiness")
    assert response.status_code == 200
