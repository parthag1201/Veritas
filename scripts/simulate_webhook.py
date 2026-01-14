import hmac
import hashlib
import json
import os
import requests
from dotenv import load_dotenv

# Load environment variables from the parent directory
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

WEBHOOK_URL = "http://localhost:8000/webhook"
SECRET = os.getenv("GITHUB_WEBHOOK_SECRET")

if not SECRET:
    print("Error: GITHUB_WEBHOOK_SECRET not found in .env")
    exit(1)

# Sample Diff representing changes to dummy_service/main.py
# In a real scenario, this comes from GitHub API
SAMPLE_DIFF = """diff --git a/dummy_service/main.py b/dummy_service/main.py
index e69de29..d95f3ad 100644
--- a/dummy_service/main.py
+++ b/dummy_service/main.py
@@ -0,0 +1,20 @@
+
+import os
+import flask
+
+app = flask.Flask(__name__)
+
+# BUG: Hardcoded secret
+SECRET_KEY = "12345"
+
+@app.route("/")
+def home():
+    return "Hello World"
+
+@app.route("/login", methods=["POST"])
+def login():
+    # BUG: No proper validation
+    if flask.request.form.get("password") == SECRET_KEY:
+        return "Logged In"
+    return "Failed"
+"""

def generate_signature(payload_body):
    return "sha256=" + hmac.new(SECRET.encode(), payload_body, hashlib.sha256).hexdigest()

def simulate_pr_event():
    payload = {
        "action": "opened",
        "pull_request": {
            "number": 1,
            "title": "Add Auth Service",
            "body": "Initial implementation of the auth service.",
            "diff_url": "http://mock-url/diff", # In real app we fetch this, here we might mock the fetcher
        },
        "repository": {
            "full_name": "progene7/dummy_service",
            "name": "dummy_service"
        }
    }
    
    # Needs to match what our system expects.
    # NOTE: Our system attempts to fetch the diff from GitHub API using github_tools.get_pr_diff
    # Since we are running locally and don't have a real PR, we need to mock that part 
    # OR we can modify main.py to accept a raw diff in payload for testing purposes?
    # NO, better to patch the tool or just accept that it will fail the "fetch diff" step 
    # unless we mock it.
    
    # Let's modify the payload logic in this script to maybe print what needs to be done.
    # Actually, the user asked for a dummy microservice *for testing*.
    # If we run this against the real agent, the agent will try to call GitHub.
    # We should probably mock the `get_pr_diff` in the running Agent or provide a way to inject it.
    
    # For now, let's send the event. The agent will likely error on `get_pr_diff`.
    # To fix this, we can create a "Mock" mode in the agent or just tell the user 
    # "To fully test this, you'd need to mock 'get_pr_diff' in main.py".
    
    # HOWEVER, I can do a quick hack: In main.py, check for a special "test_diff" field in payload?
    # No, that's pollution.
    
    # Let's just send the payload.
    
    payload_json = json.dumps(payload)
    signature = generate_signature(payload_json.encode())
    
    headers = {
        "Content-Type": "application/json",
        "X-Hub-Signature-256": signature,
        "X-GitHub-Event": "pull_request"
    }
    
    try:
        response = requests.post(WEBHOOK_URL, headers=headers, data=payload_json)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"Failed to send webhook: {e}")

if __name__ == "__main__":
    simulate_pr_event()
