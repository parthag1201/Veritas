# VERITAS (Truth)
**AI-Powered Pull Request Review Agent**

Veritas is an intelligent, event-driven agent system designed to automate code reviews. It uses Google's Gemini LLM to analyze Pull Request diffs, identifying architectural flaws, security risks, and documentation gaps.

## Features
*   **Multi-Agent Workflow**:
    *   **Architect**: Analyzes file structure and context.
    *   **Critic**: Reviews code for bugs, security issues, and style.
    *   **Scribe**: Checks for missing documentation and README updates.
*   **Web Dashboard**: Visual interface to view review history and manually trigger reviews.
*   **GitHub Integration**: Listens for Webhook events (`pull_request`) to automatically post feedback.
*   **Manual Testing**: built-in tools to test diffs without needing a live GitHub repo.

## Installation

1.  **Clone the repository**:
    ```bash
    git clone <repository_url>
    cd Veritas
    ```

2.  **Create and activate virtual environment**:
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configuration**:
    Create a `.env` file in the root directory:
    ```env
    GITHUB_TOKEN=your_github_token
    GITHUB_WEBHOOK_SECRET=your_webhook_secret
    GOOGLE_API_KEY=your_gemini_api_key
    ```
    *See `TOKEN_GUIDE.md` for help obtaining these keys.*

## Usage

### Running the Server
```bash
uvicorn main:app --reload
```
The server will start at `http://localhost:8000`.

### Web Dashboard
Open `http://localhost:8000` in your browser.
*   **Dashboard**: View a history of all processed reviews.
*   **Manual Review**:
    *   **Paste Diff**: Paste a raw git diff to test the agents immediately.
    *   **Fetch from GitHub**: Enter a Repo Name (e.g., `owner/repo`) and PR Number to fetch and analyze a real PR.

### Simulating Webhooks (for local testing)
In a separate terminal:
```bash
python scripts/simulate_webhook.py
```
This sends a mock payload to the server, which will be processed and appear in the Dashboard.

## Architecture
Veritas is built with:
*   **FastAPI**: Web server and webhook handler.
*   **LangGraph**: Orchestrates the cyclic stateful multi-agent workflow.
*   **Google Gemini**: The intelligence behind the agents (via `langchain-google-genai`).
*   **Tailwind CSS & Alpine.js**: For the responsive Web UI.

## License
MIT
