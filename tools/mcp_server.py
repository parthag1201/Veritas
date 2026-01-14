import os
from typing import List

# Simulating MCP Server tools for local repo access since we likely run this 
# where the repo is checked out or accessible.
# If this were a true remote MCP server, we would implement the protocol.
# For this agent, we will provide functions that can be bound as tools.

def read_repository_file(path: str) -> str:
    """Reads a file from the repository safely."""
    # check for path traversal
    if ".." in path:
        raise ValueError("Path traversal not allowed")
    
    # In a real scenario, we might need to map the repo path to local path
    # For now assuming we run in the root of the repo being analyzed 
    # OR we are given a full path. 
    # Let's assume relative to current working directory for simplicity
    if not os.path.exists(path):
        return f"File not found: {path}"
        
    with open(path, "r") as f:
        return f.read()

def search_codebase(query: str) -> str:
    """Simulated search."""
    # In a real app, this would use `grep` or a search engine.
    # Let's just return a placeholder or implement simple grep.
    import subprocess
    try:
        result = subprocess.check_output(["grep", "-r", query, "."], text=True)
        return result[:2000] # Limit output
    except Exception as e:
        return f"Search failed: {e}"

def get_file_tree() -> List[str]:
    """Returns file structure."""
    file_list = []
    for root, dirs, files in os.walk("."):
        if ".git" in dirs:
            dirs.remove(".git")
        for file in files:
            file_list.append(os.path.join(root, file))
    return file_list
