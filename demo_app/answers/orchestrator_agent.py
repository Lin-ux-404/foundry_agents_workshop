# Copyright (c) Microsoft. All rights reserved.

import os
from typing import List, Dict, Any, Optional
from azure.ai.agents import AgentsClient
from azure.identity import DefaultAzureCredential
from azure.ai.agents.models import ConnectedAgentTool
from .specialized_agents import DataAgent, CompensationCalculatorAgent, create_connected_agent_tool, AgentConfig
from config.orchestrator_agent_prompt import ORCHESTRATOR_AGENT_PROMPT

class OrchestratorAgent:
    """Main orchestrator agent that coordinates with specialized agents"""
    
    def __init__(self, shared_client=None):
        self.config = AgentConfig(
            name="business_orchestrator",
            description="Main orchestrator that coordinates business data queries with specialized agents",
            instructions=ORCHESTRATOR_AGENT_PROMPT
        )
        
        self.client = shared_client or AgentsClient(
            endpoint=os.environ.get("AI_FOUNDRY_PROJECT_ENDPOINT"),
            credential=DefaultAzureCredential(),
        )
        self.agent_id: Optional[str] = None
        self.connected_agents: Dict[str, str] = {}  # agent_name -> agent_id mapping
        
    async def create_with_connected_agents(self, data_agent: DataAgent, 
                                         compensation_agent: CompensationCalculatorAgent) -> str:
        """Create orchestrator with connected specialized agents"""
        # First create the specialized agents
        data_agent_id = await data_agent.create()
        compensation_agent_id = await compensation_agent.create()
        
        # Store the agent IDs
        self.connected_agents = {
            "data_agent": data_agent_id,
            "compensation_agent": compensation_agent_id
        }
        
        # Create connected agent tools
        connected_tools = []
        
        # Data agent tool
        data_tool = create_connected_agent_tool(
            agent_id=data_agent_id,
            name="alliander_data_search",
            description="Search Alliander knowledge base for customer service information, policies, and procedures"
        )
        connected_tools.extend(data_tool.definitions)
        
        # Compensation calculator tool
        compensation_tool = create_connected_agent_tool(
            agent_id=compensation_agent_id,
            name="commute_compensation_calculator", 
            description="Calculate commute compensation for employees based on distance and transportation method"
        )
        connected_tools.extend(compensation_tool.definitions)
        
        # Create the orchestrator agent with connected tools
        agent = self.client.create_agent(
            model=self.config.model_deployment_name or os.environ.get("MODEL_DEPLOYMENT_NAME"),
            name=self.config.name,
            instructions=self.config.instructions,
            tools=connected_tools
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
    
    def get_connected_agents(self) -> Dict[str, str]:
        """Get the connected agent IDs"""
        return self.connected_agents.copy()
    
    async def delete_all_agents(self, data_agent: DataAgent, 
                              compensation_agent: CompensationCalculatorAgent) -> bool:
        """Delete orchestrator and all connected agents"""
        success = True
        
        # Delete specialized agents
        if not await data_agent.delete():
            success = False
        if not await compensation_agent.delete():
            success = False
            
        # Delete orchestrator
        if not await self.delete():
            success = False
            
        return success