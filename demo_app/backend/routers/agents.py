# Copyright (c) Microsoft. All rights reserved.

from typing import Dict, List, Optional, Any
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from agent_manager import get_agent_manager


# Pydantic models
class AgentCreateResponse(BaseModel):
    message: str
    orchestrator_id: str
    data_agent_id: str
    compensation_agent_id: str
    connected_agents: Dict[str, str]


class AgentInfo(BaseModel):
    id: Optional[str]
    name: str
    description: str
    type: str
    connected_agents: Optional[Dict[str, str]] = None


class AgentsListResponse(BaseModel):
    agents: List[AgentInfo]


class DeleteResponse(BaseModel):
    message: str
    success: bool


router = APIRouter(prefix="/agents", tags=["agents"])


@router.post("/create", response_model=AgentCreateResponse)
async def create_agents():
    """Create all agents in the multi-agent system"""
    try:
        agent_manager = get_agent_manager()
        agents_info = await agent_manager.create_agents()
        return AgentCreateResponse(
            message="All agents created successfully",
            **agents_info
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create agents: {str(e)}")


@router.get("/", response_model=AgentsListResponse)
async def list_agents():
    """Get information about all agents"""
    try:
        agent_manager = get_agent_manager()
        agents_info = agent_manager.get_agents_info()
        agents = [AgentInfo(**info) for info in agents_info]
        return AgentsListResponse(agents=agents)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get agents info: {str(e)}")


@router.delete("/", response_model=DeleteResponse)
async def delete_all_agents():
    """Delete all agents"""
    try:
        agent_manager = get_agent_manager()
        success = await agent_manager.delete_agents()
        return DeleteResponse(
            message="All agents deleted successfully" if success else "Some agents failed to delete",
            success=success
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete agents: {str(e)}")


@router.get("/threads")
async def get_active_threads():
    """Get list of active thread IDs"""
    try:
        agent_manager = get_agent_manager()
        threads = agent_manager.get_active_threads()
        return {"active_threads": threads}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get active threads: {str(e)}")


@router.delete("/threads/{thread_id}")
async def clear_thread(thread_id: str):
    """Clear a specific thread"""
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