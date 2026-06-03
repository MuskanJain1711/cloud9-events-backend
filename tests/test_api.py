import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    """
    Test the server health check endpoint
    """
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "service": "Cloud9 Events API"}

def test_validation_errors():
    """
    Test that invalid inputs are rejected with 422 Unprocessable Entity
    """
    # Guest count must be > 0
    invalid_event = {
        "user_id": "a0eebc99-9c0b-4ef6-bb6d-6bb9bd380a11",
        "event_type": "Invalid Test",
        "event_date": "2026-11-28",
        "location": "Jaipur",
        "guest_count": 0,  # Invalid
        "budget": 50000
    }
    response = client.post("/api/events", json=invalid_event)
    assert response.status_code == 422
    
    # Budget must be >= 0
    invalid_event_2 = {
        "user_id": "a0eebc99-9c0b-4ef6-bb6d-6bb9bd380a11",
        "event_type": "Invalid Test 2",
        "event_date": "2026-11-28",
        "location": "Jaipur",
        "guest_count": 100,
        "budget": -100  # Invalid
    }
    response = client.post("/api/events", json=invalid_event_2)
    assert response.status_code == 422
