import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_login_rate_limiting(client):
    # Attempt to login 6 times in a row. The limit is 5 per minute per IP.
    # The 6th attempt should be blocked with HTTP 429.
    
    payload = {
        "username": "testuser_nonexistent",
        "password": "wrongpassword"
    }
    
    print("Testing Rate Limiting on /api/v1/auth/login...")
    
    responses = []
    for i in range(1, 7):
        response = client.post("/api/v1/auth/login", data=payload)
        responses.append(response)
        print(f"Attempt {i}: Status Code = {response.status_code}, Detail = {response.json().get('detail')}")
    
    # Assertions
    # First 5 should return 401 Unauthorized (because user doesn't exist)
    for i in range(5):
        assert responses[i].status_code == 401
    
    # 6th should return 429 Too Many Requests
    assert responses[5].status_code == 429
    assert "5 per 1 minute" in responses[5].json()["detail"]
    
    print("\n--- RATE LIMITING TESTS PASSED SUCCESSFULLY! ---")

if __name__ == "__main__":
    test_login_rate_limiting()