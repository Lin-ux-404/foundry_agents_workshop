# Copyright (c) Microsoft. All rights reserved.

import os
from typing import Optional, Dict, Any
from azure.ai.agents import AgentsClient
from azure.identity import DefaultAzureCredential
from azure.ai.agents.models import AzureAISearchTool, AzureAISearchQueryType, ConnectedAgentTool
from pydantic import BaseModel
from config.compensation_agent_prompt import COMPENSATION_CALCULATOR_PROMPT
from config.data_agent_prompt import DATA_AGENT_PROMPT


class AgentConfig(BaseModel):
    """Configuration for an agent"""
    name: str
    instructions: str
    description: str
    model_deployment_name: Optional[str] = None


class DataAgent:
    """Agent that uses Azure AI Search to retrieve Northwind data from PDF files"""
    
    def __init__(self, shared_client=None):
        self.config = AgentConfig(
            name="northwind_data_agent",
            description="Searches Northwind business data from PDF documents",
            instructions=DATA_AGENT_PROMPT
        )
        
        self.client = shared_client or AgentsClient(
            endpoint=os.environ.get("AI_FOUNDRY_PROJECT_ENDPOINT"),
            credential=DefaultAzureCredential(),
        )
        self.agent_id: Optional[str] = None
        
    async def create(self) -> str:
        """Create the data agent with Azure AI Search tool"""
        if self.agent_id:
            return self.agent_id
            
        # Setup Azure AI Search tool with enhanced configuration
        search_tool = AzureAISearchTool(
            index_connection_id=os.environ.get("AZURE_AI_CONNECTION_ID"),
            index_name=os.environ.get("AI_SEARCH_INDEX_NAME"),
            query_type=AzureAISearchQueryType.SIMPLE,
            top_k=5,
            filter=""
        )
        
        # Create the agent with search tool
        agent = self.client.create_agent(
            model=self.config.model_deployment_name or os.environ.get("MODEL_DEPLOYMENT_NAME"),
            name=self.config.name,
            instructions=self.config.instructions,
            tools=search_tool.definitions,
            tool_resources=search_tool.resources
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


class CompensationCalculatorAgent:
    """Agent that calculates commute compensation based on Dutch regulations"""
    
    def __init__(self, shared_client=None):
        self.config = AgentConfig(
            name="compensation_calculator_agent", 
            description="Calculates travel compensation based on distance and transportation method (car, bike, public transport, motorcycle).",
            instructions=COMPENSATION_CALCULATOR_PROMPT
        )
        
        self.client = shared_client or AgentsClient(
            endpoint=os.environ.get("AI_FOUNDRY_PROJECT_ENDPOINT"),
            credential=DefaultAzureCredential(),
        )
        self.agent_id: Optional[str] = None
    
    async def create(self) -> str:
        """Create the compensation calculator agent"""
        if self.agent_id:
            return self.agent_id
            
        # Create the agent without any tools - calculations are done in prompt
        agent = self.client.create_agent(
            model=self.config.model_deployment_name or os.environ.get("MODEL_DEPLOYMENT_NAME"),
            name=self.config.name,
            instructions=self.config.instructions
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
    



def create_connected_agent_tool(agent_id: str, name: str, description: str) -> ConnectedAgentTool:
    """Create a connected agent tool for use in the orchestrator"""
    return ConnectedAgentTool(
        id=agent_id,
        name=name,
        description=description
    )