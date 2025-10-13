# Copyright (c) Microsoft. All rights reserved.

"""
Agent package for multi-agent system
"""

from .base_agent import BaseAgent, AgentConfig
from .specialized_agents import DataAgent, CompensationCalculatorAgent, create_connected_agent_tool
from .orchestrator_agent import OrchestratorAgent

__all__ = [
    "BaseAgent",
    "AgentConfig", 
    "DataAgent",
    "CompensationCalculatorAgent",
    "OrchestratorAgent",
    "create_connected_agent_tool"
]