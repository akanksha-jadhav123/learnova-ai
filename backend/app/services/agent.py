from langgraph.graph import StateGraph, END
from typing import TypedDict
from app.services.agent_tools import TOOLS
from google import genai
from app.core.config import settings

class AgentState(TypedDict):
    query: str
    tool_name: str
    tool_output: str
    final_response: str

if settings.GEMINI_API_KEY:
    client = genai.Client(api_key=settings.GEMINI_API_KEY)
else:
    client = None

def decide_tool(state: AgentState):
    query = state["query"]
    
    prompt = f"""
    You are an AI routing agent for a study app.
    Based on the user's query, choose exactly ONE of the following tools:
    1. search_notes (Use this if the user asks about study materials, PDFs, or lectures)
    2. analyze_marks (Use this if the user asks about grades, scores, or performance)
    
    User query: "{query}"
    
    Respond with ONLY the tool name (e.g., 'search_notes' or 'analyze_marks'). Do not include quotes or punctuation.
    """
    
    response = client.models.generate_content(
        model='gemini-1.5-flash',
        contents=prompt
    )
    tool = response.text.strip().lower()
    
    if tool not in TOOLS:
        tool = "search_notes"
        
    return {"tool_name": tool}

def execute_tool(state: AgentState):
    tool_name = state["tool_name"]
    query = state["query"]
    tool_function = TOOLS[tool_name]
    output = tool_function(query)
    return {"tool_output": output}

def generate_response(state: AgentState):
    query = state["query"]
    output = state["tool_output"]
    
    prompt = f"""
    You are a helpful study assistant. A user asked: "{query}"
    
    A tool was used to gather this information:
    {output}
    
    Write a final, natural response to the user based on this information.
    """
    
    response = client.models.generate_content(
        model='gemini-1.5-flash',
        contents=prompt
    )
    return {"final_response": response.text}

workflow = StateGraph(AgentState)
workflow.add_node("decide", decide_tool)
workflow.add_node("execute", execute_tool)
workflow.add_node("respond", generate_response)

workflow.set_entry_point("decide")
workflow.add_edge("decide", "execute")
workflow.add_edge("execute", "respond")
workflow.add_edge("respond", END)

agent_app = workflow.compile()