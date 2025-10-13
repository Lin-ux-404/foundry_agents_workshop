# Copyright (c) Microsoft. All rights reserved.

import os
from typing import Dict, List, Optional, Any
from dotenv import load_dotenv
from azure.ai.agents import AgentsClient
from azure.ai.agents.models import MessageRole, ListSortOrder
from azure.identity import DefaultAzureCredential
from agents import DataAgent, CompensationCalculatorAgent, OrchestratorAgent

# Load environment variables
load_dotenv()


class AgentManager:
    """Manages the multi-agent system"""
    
    def __init__(self):
        self._client = None
        self._data_agent = None
        self._compensation_agent = None
        self._orchestrator = None
        
        # Thread management
        self.active_threads: Dict[str, Any] = {}
        
    @property
    def client(self):
        """Lazy initialization of the client"""
        if self._client is None:
            endpoint = os.environ.get("AI_FOUNDRY_PROJECT_ENDPOINT")
            if not endpoint:
                raise ValueError("AI_FOUNDRY_PROJECT_ENDPOINT environment variable is not set")
            
            self._client = AgentsClient(
                endpoint=endpoint,
                credential=DefaultAzureCredential(),
            )
        return self._client
    
    @property
    def data_agent(self):
        """Lazy initialization of data agent"""
        if self._data_agent is None:
            self._data_agent = DataAgent(shared_client=self.client)
        return self._data_agent
    
    @property
    def compensation_agent(self):
        """Lazy initialization of compensation agent"""
        if self._compensation_agent is None:
            self._compensation_agent = CompensationCalculatorAgent(shared_client=self.client)
        return self._compensation_agent
    
    @property
    def orchestrator(self):
        """Lazy initialization of orchestrator"""
        if self._orchestrator is None:
            self._orchestrator = OrchestratorAgent(shared_client=self.client)
        return self._orchestrator
        
    async def create_agents(self) -> Dict[str, str]:
        """Create all agents in the system"""
        # Create orchestrator with connected agents
        orchestrator_id = await self.orchestrator.create_with_connected_agents(
            self.data_agent, 
            self.compensation_agent
        )
        
        return {
            "orchestrator_id": orchestrator_id,
            "data_agent_id": self.data_agent.agent_id,
            "compensation_agent_id": self.compensation_agent.agent_id,
            "connected_agents": self.orchestrator.get_connected_agents()
        }
    
    async def delete_agents(self) -> bool:
        """Delete all agents"""
        return await self.orchestrator.delete_all_agents(
            self.data_agent, 
            self.compensation_agent
        )
    
    def get_agents_info(self) -> List[Dict[str, Any]]:
        """Get information about all agents"""
        agents_info = []
        
        if self.orchestrator.agent_id:
            agents_info.append({
                **self.orchestrator.get_agent_info(),
                "type": "orchestrator",
                "connected_agents": self.orchestrator.get_connected_agents()
            })
            
        if self.data_agent.agent_id:
            agents_info.append({
                **self.data_agent.get_agent_info(),
                "type": "data_agent"
            })
            
        if self.compensation_agent.agent_id:
            agents_info.append({
                **self.compensation_agent.get_agent_info(),
                "type": "compensation_agent"
            })
            
        return agents_info
    
    async def chat_with_orchestrator(self, message: str, thread_id: Optional[str] = None) -> Dict[str, Any]:
        """Chat with the orchestrator agent"""
        if not self.orchestrator.agent_id:
            raise ValueError("Orchestrator agent not created. Call create_agents() first.")
        
        # Get or create thread
        if thread_id and thread_id in self.active_threads:
            thread = self.active_threads[thread_id]
        else:
            thread = self.client.threads.create()
            if thread.id:
                self.active_threads[thread.id] = thread
        
        # Create message
        self.client.messages.create(
            thread_id=thread.id,
            role=MessageRole.USER,
            content=message
        )
        
        # Run the orchestrator
        run = self.client.runs.create_and_process(
            thread_id=thread.id, 
            agent_id=self.orchestrator.agent_id
        )
        
        if run.status == "failed":
            raise RuntimeError(f"Agent run failed: {run.last_error}")
        
        # Get the latest response
        messages = self.client.messages.list(
            thread_id=thread.id, 
            order=ListSortOrder.DESCENDING
        )
        
        agent_response = "No response received"
        for msg in messages:
            if msg.role == MessageRole.AGENT and msg.content:
                content_item = msg.content[0]
                if content_item.get('type') == 'text' and 'text' in content_item:
                    agent_response = content_item['text']['value']
                    break
        
        return {
            "response": agent_response,
            "thread_id": thread.id,
            "run_status": run.status
        }
    
    async def clear_thread(self, thread_id: str) -> bool:
        """Clear a specific thread"""
        try:
            if thread_id in self.active_threads:
                self.client.threads.delete(thread_id=thread_id)
                del self.active_threads[thread_id]
                return True
            return False
        except Exception:
            return False
    
    def get_active_threads(self) -> List[str]:
        """Get list of active thread IDs"""
        return list(self.active_threads.keys())


# Global agent manager instance - will be lazy initialized
agent_manager = None

def get_agent_manager():
    """Get or create the global agent manager instance"""
    global agent_manager
    if agent_manager is None:
        agent_manager = AgentManager()
    return agent_manager