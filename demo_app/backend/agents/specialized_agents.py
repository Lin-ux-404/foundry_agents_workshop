# Copyright (c) Microsoft. All rights reserved.

import os
from typing import Optional, Dict, Any, List
from azure.ai.agents.models import AzureAISearchTool, ConnectedAgentTool
from .base_agent import BaseAgent, AgentConfig


class DataAgent(BaseAgent):
    """Agent that uses Azure AI Search to retrieve Alliander knowledge base information"""
    
    def __init__(self):
        config = AgentConfig(
            name="alliander_data_agent",
            description="Searches Alliander knowledge base for customer service information",
            instructions="""You are an Alliander customer service data specialist. 
            Use the Azure AI Search tool to find relevant information from the Alliander knowledge base 
            to answer customer questions about:
            - Power outages and emergency procedures
            - Gas safety and emergencies  
            - Connection services and timelines
            - Billing and account information
            - Energy efficiency tips
            - Smart meter information
            
            Always provide accurate, helpful information from the knowledge base and include 
            relevant contact numbers when appropriate (like 0800-9009 for emergencies)."""
        )
        super().__init__(config)
        
    async def create(self) -> str:
        """Create the data agent with Azure AI Search tool"""
        if self.agent_id:
            return self.agent_id
            
        # Setup Azure AI Search tool
        search_tool = AzureAISearchTool(
            index_connection_id=os.environ.get("AZURE_AI_CONNECTION_ID"),
            index_name=os.environ.get("AI_SEARCH_INDEX_NAME")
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


class CompensationCalculatorAgent(BaseAgent):
    """Agent that calculates commute compensation"""
    
    def __init__(self):
        config = AgentConfig(
            name="compensation_calculator_agent", 
            description="Calculates commute compensation for employees",
            instructions="""You are a commute compensation calculator specialist.
            Use the calculate_commute_compensation function to help employees calculate their 
            travel compensation based on distance, transportation method, and frequency.
            
            Provide clear explanations of:
            - How compensation is calculated
            - What expenses are covered
            - How to submit claims
            - Maximum allowances and limits
            
            Be helpful and accurate with all calculations and explain the results clearly."""
        )
        super().__init__(config)
    
    def get_functions(self) -> List:
        """Return the functions this agent can use"""
        return [self.calculate_commute_compensation]
    
    def calculate_commute_compensation(self, distance_km: float, days_per_week: int = 5, 
                                    transportation_method: str = "car", 
                                    fuel_price_per_liter: float = 1.75) -> Dict[str, Any]:
        """
        Calculate commute compensation based on distance and transportation method.
        
        Args:
            distance_km: One-way distance in kilometers
            days_per_week: Number of working days per week (default: 5)
            transportation_method: 'car', 'public_transport', 'bike', or 'motorcycle'
            fuel_price_per_liter: Current fuel price per liter in euros (default: €1.75)
        
        Returns:
            Dictionary with compensation calculation details
        """
        # Standard rates (example rates - adjust as needed)
        rates = {
            "car": 0.21,  # €0.21 per km (Dutch standard rate)
            "motorcycle": 0.21,  # Same as car
            "public_transport": 0.80,  # Actual cost reimbursement ratio
            "bike": 0.05  # Small compensation for bike maintenance
        }
        
        if transportation_method not in rates:
            return {"error": "Invalid transportation method. Use 'car', 'public_transport', 'bike', or 'motorcycle'"}
        
        # Calculate daily and monthly compensation
        daily_distance = distance_km * 2  # Round trip
        rate = rates[transportation_method]
        
        daily_compensation = daily_distance * rate
        weekly_compensation = daily_compensation * days_per_week
        monthly_compensation = weekly_compensation * 4.33  # Average weeks per month
        yearly_compensation = monthly_compensation * 12
        
        # Special calculations for different transport methods
        if transportation_method == "car":
            # Calculate fuel cost estimation
            avg_consumption = 8.0  # liters per 100km (average)
            fuel_cost_per_trip = (daily_distance * avg_consumption / 100) * fuel_price_per_liter
            daily_fuel_cost = fuel_cost_per_trip
            monthly_fuel_cost = daily_fuel_cost * days_per_week * 4.33
            
            additional_info = {
                "estimated_monthly_fuel_cost": round(monthly_fuel_cost, 2),
                "compensation_vs_fuel_ratio": round((monthly_compensation / monthly_fuel_cost * 100), 1) if monthly_fuel_cost > 0 else 0
            }
        elif transportation_method == "public_transport":
            additional_info = {
                "note": "80% of actual public transport costs are typically reimbursed",
                "max_monthly_limit": 400  # Example limit
            }
        else:
            additional_info = {}
        
        return {
            "transportation_method": transportation_method,
            "distance_one_way_km": distance_km,
            "daily_round_trip_km": daily_distance,
            "days_per_week": days_per_week,
            "rate_per_km_euros": rate,
            "daily_compensation_euros": round(daily_compensation, 2),
            "weekly_compensation_euros": round(weekly_compensation, 2),
            "monthly_compensation_euros": round(monthly_compensation, 2),
            "yearly_compensation_euros": round(yearly_compensation, 2),
            **additional_info
        }


def create_connected_agent_tool(agent_id: str, name: str, description: str) -> ConnectedAgentTool:
    """Create a connected agent tool for use in the orchestrator"""
    return ConnectedAgentTool(
        id=agent_id,
        name=name,
        description=description
    )