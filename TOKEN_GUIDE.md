# VERITAS Setup Guide - Reviewing Tokens

To run VERITAS, you need to configure the following secrets in your `.env` file.

## 1. GITHUB_TOKEN
**Purpose**: Allows the agent to read PRs, diffs, and post comments on your behalf.
**How to acquire**:
1. Log in to GitHub.
2. Go to **Settings** > **Developer settings** > **Personal access tokens** > **Tokens (classic)**.
3. Click **Generate new token (classic)**.
4. Select the following scopes:
    - `repo` (Full control of private repositories) - *Required for reading diffs and posting comments*
    - `workflow` (optional, if triggering actions)
5. Generate and copy the token.

## 2. GITHUB_WEBHOOK_SECRET
**Purpose**: Verifies that incoming webhook requests actually came from GitHub.
**How to acquire**:
1. Go to your GitHub Repository > **Settings** > **Webhooks**.
2. Click **Add webhook**.
3. In the **Payload URL**, enter your server's public URL (e.g., `https://your-domain.com/webhook`).
    - *Note: For local testing, use a tool like `ngrok` to get a public URL forwarding to localhost:8000*.
4. In **Content type**, select `application/json`.
5. In **Secret**, type a strong random string (e.g., specific-password-for-this-hook).
6. Copy this string; this is your `GITHUB_WEBHOOK_SECRET`.

## 3. GOOGLE_API_KEY
**Purpose**: Powers the Gemini 1.5 Pro agents (Critic, Scribe, Architect).
**How to acquire**:
1. Go to [Google AI Studio](https://aistudio.google.com/).
2. Click **Get API key**.
3. Create a key in a new or existing project.
4. Copy the API key.

---
**Example .env file:**
```bash
GITHUB_TOKEN=ghp_...
GITHUB_WEBHOOK_SECRET=my_super_secret_string
GOOGLE_API_KEY=AIzaSy...
```
