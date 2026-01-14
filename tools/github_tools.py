import os
from github import Github
from typing import List, Dict

def get_github_client():
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        raise ValueError("GITHUB_TOKEN not set")
    return Github(token)

def get_pr_diff(repo_name: str, pr_number: int) -> str:
    print(f"DEBUG: get_pr_diff called with repo_name='{repo_name}'")
    # MOCK for local testing
    if repo_name == "progene7/dummy_service":
        return """diff --git a/dummy_service/main.py b/dummy_service/main.py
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
+# BUG: Hardcoded secret (Critique should catch this)
+SECRET_KEY = "12345"
+
+@app.route("/")
+def home():
+    return "Hello World"
+
+@app.route("/login", methods=["POST"])
+def login():
+    # BUG: No proper validation (Critique should catch this)
+    if flask.request.form.get("password") == SECRET_KEY:
+        return "Logged In"
+    return "Failed"
+"""

    g = get_github_client()
    repo = g.get_repo(repo_name)
    pr = repo.get_pull(pr_number)

    import requests
    headers = {"Authorization": f"token {os.getenv('GITHUB_TOKEN')}", "Accept": "application/vnd.github.v3.diff"}
    response = requests.get(pr.diff_url, headers=headers)
    response.raise_for_status()
    return response.text

def post_comment(repo_name: str, pr_number: int, body: str):
    if repo_name == "progene7/dummy_service":
        print(f"\n[MOCK GITHUB] Posting comment to PR #{pr_number}:\n{body}\n")
        return

    g = get_github_client()
    repo = g.get_repo(repo_name)
    pr = repo.get_pull(pr_number)
    pr.create_issue_comment(body)

def get_pr_files(repo_name: str, pr_number: int) -> List[str]:
    g = get_github_client()
    repo = g.get_repo(repo_name)
    pr = repo.get_pull(pr_number)
    return [f.filename for f in pr.get_files()]
