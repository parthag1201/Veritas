import os
import yaml
from fastapi import FastAPI, Request, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from datetime import datetime
from langgraph.graph import StateGraph, END
from dotenv import load_dotenv

from state import AgentState
from agents.critic import critic_node
from agents.scribe import scribe_node
from agents.architect import architect_node
from utils.security import verify_signature
from utils.diff_parser import parse_diff
from tools.github_tools import get_pr_diff, post_comment

load_dotenv()

# Load Config
with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

app = FastAPI()

# --- In-Memory History ---
HISTORY = []

class ManualReviewRequest(BaseModel):
    repo_name: str
    diff: str

class AnalyzePRRequest(BaseModel):
    repo_name: str
    pr_number: int

# --- LangGraph Workflow Definition ---
def build_graph():
    builder = StateGraph(AgentState)
    
    # Add Nodes
    builder.add_node("architect", architect_node)
    builder.add_node("critic", critic_node)
    builder.add_node("scribe", scribe_node)
    
    # Define Edges
    builder.set_entry_point("architect")
    
    # Parallel execution of Critic and Scribe after Architect
    builder.add_edge("architect", "critic")
    builder.add_edge("architect", "scribe")
    
    # Convergence
    builder.add_edge("critic", END)
    builder.add_edge("scribe", END)
    
    return builder.compile()

workflow = build_graph()

async def process_webhook_payload(payload: dict):
    """
    Background task to process the webhook payload.
    """
    print("DEBUG: Webhook processing started.")
    action = payload.get("action")
    if action not in ["opened", "synchronize"]:
        return

    pr = payload.get("pull_request")
    if not pr:
        return

    repo = payload.get("repository", {})
    repo_name = repo.get("full_name")
    pr_number = pr.get("number")
    
    # 1. Fetch Diff
    try:
        raw_diff = get_pr_diff(repo_name, pr_number)
        cleaned_diff = parse_diff(raw_diff)
    except Exception as e:
        print(f"Error fetching diff: {e}")
        return

    # 2. Init State
    initial_state = AgentState(
        pr_metadata=pr,
        diff_raw=cleaned_diff,
        relevant_files=[],
        review_comments=[],
        doc_updates=[],
        is_ready_to_post=False
    )
    
    # 3. Invoke Agent Workflow
    # Note: invoke is synchronous, for async workflow use ainvoke
    try:
        print("DEBUG: Invoking workflow...")
        final_state = await workflow.ainvoke(initial_state)
        print("DEBUG: Workflow finished.")

        
        # 4. Post Feedback
        comments = final_state.get("review_comments", [])
        doc_updates = final_state.get("doc_updates", [])
        
        combined_feedback = "# VERITAS Review\n\n"
        
        if comments:
            combined_feedback += "## Critic Feedback\n" + "\n\n".join(comments) + "\n\n"
            
        if doc_updates:
            combined_feedback += "## Documentation Updates\n" + "\n\n".join(doc_updates) + "\n\n"
            
        if comments or doc_updates:
            post_comment(repo_name, pr_number, combined_feedback)
            
        # Save to History
        HISTORY.insert(0, {
            "id": len(HISTORY) + 1,
            "repo_name": repo_name,
            "pr_number": pr_number,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "diff_raw": cleaned_diff,
            "comments": comments,
            "doc_updates": doc_updates
        })
            
    except Exception as e:
        print(f"Error in workflow execution: {e}")


@app.get("/api/history")
async def get_history():
    return HISTORY

@app.post("/api/manual-review")
async def manual_review(req: ManualReviewRequest):
    # Init State
    initial_state = AgentState(
        pr_metadata={"title": "Manual Review"},
        diff_raw=req.diff,
        relevant_files=[],
        review_comments=[],
        doc_updates=[],
        is_ready_to_post=False
    )
    
    # Run Workflow
    final_state = await workflow.ainvoke(initial_state)
    
    comments = final_state.get("review_comments", [])
    doc_updates = final_state.get("doc_updates", [])
    
    combined_result = ""
    if comments:
        combined_result += "## Critic Feedback\n" + "\n\n".join(comments) + "\n\n"
    if doc_updates:
        combined_result += "## Documentation Updates\n" + "\n\n".join(doc_updates) + "\n\n"
        
    # Save to History
    HISTORY.insert(0, {
        "id": len(HISTORY) + 1,
        "repo_name": req.repo_name,
        "pr_number": "Manual",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "diff_raw": req.diff,
        "comments": comments,
        "doc_updates": doc_updates
    })
    
    return {"result": combined_result}

@app.post("/api/analyze-pr")
async def analyze_pr(req: AnalyzePRRequest):
    try:
        # Fetch Diff
        raw_diff = get_pr_diff(req.repo_name, req.pr_number)
        cleaned_diff = parse_diff(raw_diff)
        
        # Init State
        initial_state = AgentState(
            pr_metadata={"title": f"PR #{req.pr_number}", "number": req.pr_number, "repo": req.repo_name},
            diff_raw=cleaned_diff,
            relevant_files=[],
            review_comments=[],
            doc_updates=[],
            is_ready_to_post=False
        )
        
        # Run Workflow
        final_state = await workflow.ainvoke(initial_state)
        
        comments = final_state.get("review_comments", [])
        doc_updates = final_state.get("doc_updates", [])
        
        combined_result = ""
        if comments:
            combined_result += "## Critic Feedback\n" + "\n\n".join(comments) + "\n\n"
        if doc_updates:
            combined_result += "## Documentation Updates\n" + "\n\n".join(doc_updates) + "\n\n"
            
        # Save to History
        HISTORY.insert(0, {
            "id": len(HISTORY) + 1,
            "repo_name": req.repo_name,
            "pr_number": req.pr_number,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "diff_raw": raw_diff, # Store raw for display
            "comments": comments,
            "doc_updates": doc_updates
        })
        
        return {"result": combined_result}
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"error": str(e)}

@app.get("/")
async def serve_ui():
    return FileResponse("static/index.html")

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.post("/webhook")
async def webhook_listener(request: Request, background_tasks: BackgroundTasks):
    await verify_signature(request)
    payload = await request.json()
    
    # Offload processing to background task to respond quickly to GitHub
    # DEBUG: Running synchronously to debug
    # background_tasks.add_task(process_webhook_payload, payload)
    await process_webhook_payload(payload)
    
    return {"status": "accepted"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
