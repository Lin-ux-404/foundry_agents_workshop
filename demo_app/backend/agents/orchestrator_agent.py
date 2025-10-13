# Copyright (c) Microsoft. All rights reserved.

import os
from typing import List, Dict, Any, Optional
from azure.ai.agents.models import ConnectedAgentTool
from .base_agent import BaseAgent, AgentConfig
from .specialized_agents import DataAgent, CompensationCalculatorAgent, create_connected_agent_tool


class OrchestratorAgent(BaseAgent):
    """Main orchestrator agent that coordinates with specialized agents"""
    
    def __init__(self):
        config = AgentConfig(
            name="alliander_orchestrator",
            description="Main orchestrator that coordinates customer service tasks with specialized agents",
            instructions="""You are the main Alliander customer service orchestrator assistant.
            You coordinate with specialized agents to provide comprehensive customer service.
            
            You have access to:
            1. Data Agent - For searching Alliander knowledge base (outages, procedures, policies)
            2. Compensation Calculator Agent - For calculating commute compensation
            
            When customers ask about:
            - Power outages, gas emergencies, connection services → Use the Data Agent
            - Commute compensation, travel allowances → Use the Compensation Calculator Agent
            - General questions → You can answer directly or route to appropriate agent
            
            Always be helpful, professional, and route complex queries to the right specialist.
            Provide clear, actionable responses and include relevant contact information when needed."""
        )
        super().__init__(config)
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