import hmac
import hashlib
import os
import json
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# Mock Environment Variables
os.environ["GITHUB_WEBHOOK_SECRET"] = "test_secret"
os.environ["GITHUB_TOKEN"] = "test_token"
os.environ["GOOGLE_API_KEY"] = "test_key"

def test_webhook_signature_success():
    payload = {"action": "opened", "pull_request": {"number": 1}}
    body = json.dumps(payload).encode()
    secret = "test_secret"
    signature = "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    
    response = client.post(
        "/webhook",
        headers={"X-Hub-Signature-256": signature},
        content=body
    )
    assert response.status_code == 200
    assert response.json() == {"status": "accepted"}

def test_webhook_signature_failure():
    response = client.post(
        "/webhook",
        headers={"X-Hub-Signature-256": "sha256=invalid"},
        json={}
    )
    assert response.status_code == 401
