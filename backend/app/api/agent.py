from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from app.services.agent import agent_app
from app.api.auth import get_current_user
from app.models import User

router = APIRouter()

class AgentRequest(BaseModel):
    query: str

@router.post("/agent")
async def run_agent(
    request: AgentRequest,
    current_user: User = Depends(get_current_user)
):
    try:
        # Initialize the state
        initial_state = {
            "query": request.query,
            "tool_name": "",
            "tool_output": "",
            "final_response": ""
        }
        
        # Run the LangGraph agent
        result = agent_app.invoke(initial_state)
        
        return {
            "answer": result["final_response"],
            "tool_used": result["tool_name"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))