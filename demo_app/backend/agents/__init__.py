# Copyright (c) Microsoft. All rights reserved.

"""
Agent package for multi-agent system
"""

from .specialized_agents import DataAgent, CompensationCalculatorAgent, create_connected_agent_tool, AgentConfig
from .orchestrator_agent import OrchestratorAgent

__all__ = [
    "AgentConfig", 
    "DataAgent",
    "CompensationCalculatorAgent",
    "OrchestratorAgent",
    "create_connected_agent_tool"
]