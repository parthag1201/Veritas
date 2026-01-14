from typing import Dict, Any
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from state import AgentState
from tools.mcp_server import get_file_tree, read_repository_file
import os

def architect_node(state: AgentState) -> Dict[str, Any]:
    """
    The Architect Agent determines which other files in the repo are relevant to the current diff.
    """
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=os.getenv("GOOGLE_API_KEY"))
    
    # Get file list to help identify relevant files
    # Note: For large repos this might strictly need RAG, here we simplify by listing files
    # or just asking the LLM what it thinks it needs based on imports in the diff (if we parsed them).
    # Let's simple ask it to predict based on file names in diff.
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a software architect. Given a code diff, identify which other files in the codebase might be relevant to understand the context of these changes. Return a list of filenames."),
        ("user", "Diff:\n{diff}\n\nRepository File Structure (sample):\n{files}")
    ])
    
    # We'll just pass a truncated file list or assume the LLM knows common patterns
    files = get_file_tree()
    files_str = "\n".join(files[:100]) # simple truncation
    
    chain = prompt | llm
    
    response = chain.invoke({
        "diff": state.get("diff_raw", "")[:5000], # truncate diff for context search
        "files": files_str
    })
    
    # In a real system, we would then parse the response and fetch the content of those files
    # For now, let's just store the LLM's thought process as "relevant_context"
    # or actually try to read a file if it outputs a clear path.
    # We will just store the raw text for the Critic to use as "context"
    
    return {"relevant_files": [response.content]}
