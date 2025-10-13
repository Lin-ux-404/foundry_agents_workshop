# Copyright (c) Microsoft. All rights reserved.

import os
from typing import Optional, Dict, Any
from azure.ai.agents import AgentsClient
from azure.identity import DefaultAzureCredential
from azure.ai.agents.models import FunctionTool, ToolSet
from pydantic import BaseModel


class AgentConfig(BaseModel):
    """Configuration for an agent"""
    name: str
    instructions: str
    description: str
    model_deployment_name: Optional[str] = None


class BaseAgent:
    """Base class for all agents"""
    
    def __init__(self, config: AgentConfig):
        self.config = config
        self.client = AgentsClient(
            endpoint=os.environ.get("AI_FOUNDRY_PROJECT_ENDPOINT"),
            credential=DefaultAzureCredential(),
        )
        self.agent_id: Optional[str] = None
        self.toolset: Optional[ToolSet] = None
        
    async def create(self) -> str:
        """Create the agent and return its ID"""
        if self.agent_id:
            return self.agent_id
            
        # Setup toolset if needed
        if hasattr(self, 'get_functions') and callable(self.get_functions):
            functions = self.get_functions()
            if functions:
                function_tool = FunctionTool(functions)
                self.toolset = ToolSet()
                self.toolset.add(function_tool)
                self.client.enable_auto_function_calls(self.toolset)
        
        # Create the agent
        agent = self.client.create_agent(
            model=self.config.model_deployment_name or os.environ.get("MODEL_DEPLOYMENT_NAME"),
            name=self.config.name,
            instructions=self.config.instructions,
            toolset=self.toolset
        )
        
        self.agent_id = agent.id
        return self.agent_id
    
    async def delete(self) -> bool:
        """Delete the agent"""
        if self.agent_id:
            try:
                self.client.delete_agent(agent_id=self.agent_id)
                self.agent_id = None
                return True
            except Exception:
                return False
        return False
    
    def get_agent_info(self) -> Dict[str, Any]:
        """Get agent information"""
        return {
            "id": self.agent_id,
            "name": self.config.name,
            "description": self.config.description,
            "instructions": self.config.instructions
        }