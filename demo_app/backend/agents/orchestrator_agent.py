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
        """
        TODO: Create orchestrator agent with connected specialized agents
        
        EXERCISE OBJECTIVE:
        Learn how to create a multi-agent system where an orchestrator agent
        coordinates with specialized agents to handle different types of tasks.
        
        LEARNING GOALS:
        - Understand agent orchestration patterns
        - Learn to connect multiple agents as tools
        - Implement agent lifecycle coordination
        - Work with ConnectedAgentTool for inter-agent communication
        
        IMPLEMENTATION STEPS:
        
        Step 1: Create the specialized agents
        - Call the create() method on both data_agent and compensation_agent
        - Store their returned agent IDs in variables (data_agent_id, compensation_agent_id)
        - Remember to use 'await' since these are async operations
        
        Step 2: Store agent references
        - Update self.connected_agents dictionary with:
          * "data_agent": data_agent_id
          * "compensation_agent": compensation_agent_id
        
        Step 3: Create connected agent tools
        - Initialize an empty list called 'connected_tools'
        - Create a data agent tool using create_connected_agent_tool():
          * agent_id: data_agent_id
          * name: "alliander_data_search"  
          * description: "Search Alliander knowledge base for customer service information, policies, and procedures"
        - Add the tool's definitions to connected_tools using extend()
        - Create a compensation agent tool using create_connected_agent_tool():
          * agent_id: compensation_agent_id
          * name: "commute_compensation_calculator"
          * description: "Calculate commute compensation for employees based on distance and transportation method"
        - Add this tool's definitions to connected_tools using extend()
        
        Step 4: Create the orchestrator agent
        - Use self.client.create_agent() with parameters:
          * model: self.config.model_deployment_name or os.environ.get("MODEL_DEPLOYMENT_NAME")
          * name: self.config.name
          * instructions: self.config.instructions  
          * tools: connected_tools (the list you built in step 3)
        
        Step 5: Store and return the agent ID
        - Set self.agent_id = agent.id
        - Return self.agent_id
        
        Args:
            data_agent (DataAgent): The data retrieval agent instance
            compensation_agent (CompensationCalculatorAgent): The compensation calculation agent instance
            
        Returns:
            str: The orchestrator agent ID
        """
        
        # TODO: Step 1 - Create the specialized agents
        # Hint: Use await data_agent.create() and await compensation_agent.create()
        
        # TODO: Step 2 - Store the agent IDs in self.connected_agents dictionary
        
        # TODO: Step 3 - Create connected agent tools
        # Hint: Initialize connected_tools = [], then create and extend tools
        
        # TODO: Step 4 - Create the orchestrator agent with the connected tools
        # Hint: Use self.client.create_agent() with all required parameters
        
        # TODO: Step 5 - Store and return the agent ID
        # Hint: self.agent_id = agent.id, then return self.agent_id
        
        pass  # Remove this line when you implement the method
    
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