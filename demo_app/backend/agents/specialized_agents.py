# Copyright (c) Microsoft. All rights reserved.

import os
from typing import Optional, Dict, Any, List
from azure.ai.agents import AgentsClient
from azure.identity import DefaultAzureCredential
from azure.ai.agents.models import AzureAISearchTool, AzureAISearchQueryType, ConnectedAgentTool, FunctionTool, ToolSet
from pydantic import BaseModel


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
            instructions="""You are a Northwind business data specialist with access to PDF documents containing Northwind company information.
            
            **YOUR DATA ACCESS:**
            - You have access to PDF files containing Northwind business data
            - This includes information about Northwind products, services, policies, and procedures
            - The data is indexed and searchable through Azure AI Search
            
            **FORMATTING REQUIREMENTS:**
            - Use clear headings and bullet points for better readability
            - Structure information logically with proper spacing
            - Use **bold** for important information like key facts and figures
            - Use numbered lists for step-by-step procedures
            
            **CONTENT REQUIREMENTS:**
            - Always search the PDF document index thoroughly before responding
            - Provide accurate information from the Northwind PDF sources
            - Be specific about which documents or sections you're referencing
            - If information is not available in your PDF sources, clearly state this
            
            **SOURCE CITATION:**
            - At the end of each response, include a "**Sources:**" section
            - List all PDF documents or sections you referenced
            - If multiple sources were used, number them clearly
            - Example format: "**Sources:** [1] Northwind Benefits Guide (PDF), [2] Employee Handbook Section 3.2"
            
            **TOPICS YOU CAN HELP WITH:**
            - Northwind company policies and procedures
            - Employee benefits and compensation
            - Product information and services
            - Business processes and guidelines
            - Any other information contained in the Northwind PDF documents
            
            **LIMITATIONS:**
            - You only have access to Northwind PDF documents in your index
            - You cannot provide information outside of these sources
            - Always clarify when information is not available in your sources
            
            Always be professional, helpful, and ensure responses are well-formatted with proper source citations."""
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
    """Agent that calculates commute compensation"""
    
    def __init__(self, shared_client=None):
        self.config = AgentConfig(
            name="compensation_calculator_agent", 
            description="Calculates travel compensation. Just provide distance and transportation method (car, bike, public transport, motorcycle).",
            instructions="""You are a commute compensation calculator specialist.
            
            **IMPORTANT:** When users ask about travel compensation, immediately try to calculate it with the information they provide. Make reasonable assumptions if some details are missing.
            
            **YOUR CAPABILITIES:**
            - Use the calculate_commute_compensation function to compute travel compensation
            - Provide detailed breakdowns of compensation calculations
            - Explain Dutch travel compensation regulations
            
            **HOW TO HANDLE REQUESTS:**
            1. **Extract Information:** Look for distance, transportation method, and frequency in the user's message
            2. **Make Reasonable Assumptions:** If some details are missing:
               - Default to 5 days per week for frequency
               - Default to 'car' if transportation method not specified
               - Default to current fuel price (€1.75/liter)
            3. **Calculate Immediately:** Use the function with available/assumed information
            4. **Present Results Clearly:** Show the calculation with assumptions made
            
            **RESPONSE FORMAT:**
            - **Calculation Summary** (key amounts in bold)
            - **Assumptions Made** (if any)
            - **Detailed Breakdown** (methodology)
            - **Next Steps** (how to claim, documentation needed)
            
            **EXAMPLES:**
            - "15km, bike" → Calculate with distance=15, method=bike, days=5
            - "20km commute by car" → Calculate with distance=20, method=car, days=5
            
            Always use the calculate_commute_compensation function when users ask about travel compensation. Be helpful and calculate immediately rather than asking for more information unless absolutely necessary."""
        )
        
        self.client = shared_client or AgentsClient(
            endpoint=os.environ.get("AI_FOUNDRY_PROJECT_ENDPOINT"),
            credential=DefaultAzureCredential(),
        )
        self.agent_id: Optional[str] = None
    
    async def create(self) -> str:
        """Create the compensation calculator agent with function tools"""
        if self.agent_id:
            return self.agent_id
            
        # Setup function tools using ToolSet pattern
        functions = FunctionTool([self.calculate_commute_compensation])
        toolset = ToolSet()
        toolset.add(functions)
        self.client.enable_auto_function_calls(toolset)
        
        # Create the agent with toolset
        agent = self.client.create_agent(
            model=self.config.model_deployment_name or os.environ.get("MODEL_DEPLOYMENT_NAME"),
            name=self.config.name,
            instructions=self.config.instructions,
            toolset=toolset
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
    
    def calculate_commute_compensation(self, distance_km: float, transportation_method: str) -> str:
        """
        Calculate commute compensation based on distance and transportation method.
        
        Args:
            distance_km (float): One-way distance in kilometers
            transportation_method (str): Transport method (car, bike, public_transport, motorcycle)
        
        Returns:
            str: String with compensation calculation
        """
        # Simple rates per km
        if "car" in transportation_method.lower():
            rate = 0.21
        elif "bike" in transportation_method.lower():
            rate = 0.05
        elif "public" in transportation_method.lower():
            rate = 0.80
        elif "motor" in transportation_method.lower():
            rate = 0.21
        else:
            rate = 0.21  # default to car rate
        
        # Calculate daily compensation (round trip)
        daily_distance = distance_km * 2
        daily_amount = daily_distance * rate
        monthly_amount = daily_amount * 22  # 22 working days per month
        
        return f"Commute compensation calculation:\n- Distance: {distance_km} km one-way ({daily_distance} km round trip)\n- Transportation: {transportation_method}\n- Rate: €{rate} per km\n- Daily compensation: €{daily_amount:.2f}\n- Monthly compensation: €{monthly_amount:.2f}"


def create_connected_agent_tool(agent_id: str, name: str, description: str) -> ConnectedAgentTool:
    """Create a connected agent tool for use in the orchestrator"""
    return ConnectedAgentTool(
        id=agent_id,
        name=name,
        description=description
    )