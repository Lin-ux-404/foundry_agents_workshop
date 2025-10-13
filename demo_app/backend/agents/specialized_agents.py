# Copyright (c) Microsoft. All rights reserved.

"""
EXERCISE: Specialized Agents Implementation
==========================================

In this exercise, you will implement two specialized AI agents:
1. DataAgent - Retrieves data from PDF documents using Azure AI Search
2. CompensationCalculatorAgent - Calculates travel compensation based on Dutch regulations

Learning Objectives:
- Understand how to create specialized AI agents with specific capabilities
- Learn to integrate Azure AI Search with agents for document retrieval
- Implement agent lifecycle management (create, delete, get info)
- Work with agent tools and resources
- Create connected agent tools for orchestration

Instructions:
1. Complete the TODO sections below
2. Implement the missing methods for both agents
3. Test your implementation using the provided structure
4. Pay attention to error handling and resource management
"""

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
    """
    TODO: Implement a specialized agent for data retrieval
    
    This agent should:
    - Use Azure AI Search to retrieve data from PDF documents
    - Search through Northwind business data
    - Handle search queries and return relevant information
    
    Key components to implement:
    - Agent initialization with proper configuration
    - Azure AI Search tool setup
    - Agent creation and lifecycle management
    """
    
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
        """
        TODO: Create the data agent with Azure AI Search capabilities
        
        Instructions:
        1. Check if agent already exists (return existing agent_id if it does)
        
        2. Set up Azure AI Search tool with:
           - index_connection_id from AZURE_AI_CONNECTION_ID env var
           - index_name from AI_SEARCH_INDEX_NAME env var  
           - query_type: AzureAISearchQueryType.SIMPLE
           - top_k: 5 (return top 5 search results)
           - filter: "" (empty filter)
        
        3. Create the agent using client.create_agent() with:
           - model from MODEL_DEPLOYMENT_NAME env var (or config override)
           - name from config
           - instructions from config
           - tools from search_tool.definitions
           - tool_resources from search_tool.resources
        
        4. Store and return the agent.id
        
        Returns:
            str: The created agent ID
        """
        # TODO: Implement agent creation logic here
        pass
    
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
        """
        TODO: Return agent information dictionary
        
        Instructions:
        Return a dictionary containing:
        - "id": self.agent_id
        - "name": self.config.name  
        - "description": self.config.description
        - "instructions": self.config.instructions
        
        Returns:
            Dict[str, Any]: Agent information dictionary
        """
        # TODO: Implement info retrieval here
        pass


class CompensationCalculatorAgent:
    """
    TODO: Implement a specialized agent for compensation calculations
    
    This agent should:
    - Calculate travel compensation based on Dutch regulations
    - Handle different transportation methods (car, bike, public transport, motorcycle)
    - Process distance and calculate appropriate compensation
    
    Key components to implement:
    - Agent initialization with compensation-specific configuration
    - Agent creation without additional tools (uses prompt-based calculations)
    - Proper lifecycle management
    """
    
    def __init__(self, shared_client=None):
        """
        TODO: Initialize the CompensationCalculatorAgent
        
        Instructions:
        1. Create an AgentConfig with:
           - name: "compensation_calculator_agent"
           - description: "Calculates travel compensation based on distance and transportation method (car, bike, public transport, motorcycle)."
           - instructions: COMPENSATION_CALCULATOR_PROMPT (imported at top)
        
        2. Set up the Azure AI client (same pattern as DataAgent)
        
        3. Initialize agent_id as None
        """
        # TODO: Implement initialization logic here
        pass
    
    async def create(self) -> str:
        """
        TODO: Create the compensation calculator agent
        
        Instructions:
        1. Check if agent already exists (return existing agent_id if it does)
        
        2. Create the agent using client.create_agent() with:
           - model from MODEL_DEPLOYMENT_NAME env var (or config override)
           - name from config
           - instructions from config
           - NOTE: This agent doesn't need tools - calculations are done via prompt
        
        3. Store and return the agent.id
        
        Returns:
            str: The created agent ID
        """
        # TODO: Implement agent creation logic here
        pass
    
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