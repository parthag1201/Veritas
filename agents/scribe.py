from typing import Dict, Any
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from state import AgentState
import os

def scribe_node(state: AgentState) -> Dict[str, Any]:
    """
    The Scribe Agent identifies missing documentation and outdated README sections.
    """
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=os.getenv("GOOGLE_API_KEY"))
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a documentation expert. Identify any functions or classes in the diff that are missing docstrings. Also check if the changes require updates to README.md."),
        ("user", "Analyze the following diff for missing documentation:\n\n{diff}")
    ])
    
    chain = prompt | llm
    
    response = chain.invoke({
        "diff": state.get("diff_raw", "")
    })
    
    return {"doc_updates": [response.content]}
