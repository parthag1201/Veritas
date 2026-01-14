import re

def parse_diff(diff_text: str) -> str:
    """
    Cleans and processes the raw PR diff.
    Removes metadata and excessive whitespace to save context window.
    """
    # Simple cleaning: remove index lines, chunk logic could be added here
    lines = diff_text.splitlines()
    cleaned_lines = []
    
    for line in lines:
        if line.startswith("index "):
            continue
        if line.startswith("diff --git"):
            cleaned_lines.append(f"\n{line}")  # Add spacing between files
            continue
        cleaned_lines.append(line)
        
    return "\n".join(cleaned_lines)
