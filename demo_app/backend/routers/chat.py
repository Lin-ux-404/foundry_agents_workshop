from typing import Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from agent_manager import get_agent_manager


# Pydantic models
class ChatMessage(BaseModel):
    message: str
    thread_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    thread_id: str
    run_status: str


router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/", response_model=ChatResponse)
async def chat_with_orchestrator(chat_message: ChatMessage):
    """
    Chat with the orchestrator agent that coordinates with specialized agents
    """
    try:
        agent_manager = get_agent_manager()
        # Ensure agents are created
        if not agent_manager.orchestrator.agent_id:
            raise HTTPException(
                status_code=400, 
                detail="Agents not initialized. Please create agents first via /agents/create"
            )
        
        # Chat with orchestrator
        result = await agent_manager.chat_with_orchestrator(
            message=chat_message.message,
            thread_id=chat_message.thread_id
        )
        
        return ChatResponse(
            response=result["response"],
            thread_id=result["thread_id"],
            run_status=result["run_status"]
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing chat: {str(e)}")


@router.delete("/{thread_id}")
async def clear_chat_thread(thread_id: str):
    """
    Clear a specific chat thread
    """
    try:
        agent_manager = get_agent_manager()
        success = await agent_manager.clear_thread(thread_id)
        if success:
            return {"message": f"Thread {thread_id} cleared successfully"}
        else:
            raise HTTPException(status_code=404, detail="Thread not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to clear thread: {str(e)}")