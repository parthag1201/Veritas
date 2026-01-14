from typing import Dict, Any
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from state import AgentState
import os

def critic_node(state: AgentState) -> Dict[str, Any]:
    """
    The Critic Agent allows analyzes the diff for errors and security risks.
    """
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=os.getenv("GOOGLE_API_KEY"))
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a senior SDE expert. Your goal is to identify architectural flaws, logical errors, and security risks in the provided code diff. Do not focus on minor typos unless they cause errors."),
        ("user", "Review the following diff:\n\n{diff}\n\nRelevant Context:\n{context}")
    ])
    
    chain = prompt | llm
    
    # Format context for the prompt
    context_str = "\n".join(state.get("relevant_files", []))
    
    response = chain.invoke({
        "diff": state.get("diff_raw", ""),
        "context": context_str
    })
    
    return {"review_comments": [response.content]}
