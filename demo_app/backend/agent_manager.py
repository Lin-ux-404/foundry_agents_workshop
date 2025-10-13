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
        """
        TODO: Implement chat functionality with the orchestrator agent
        
        EXERCISE OBJECTIVE:
        Learn how to implement a complete chat workflow with Azure AI agents,
        including thread management, message handling, and response processing.
        
        LEARNING GOALS:
        - Understand agent conversation threads and their lifecycle
        - Learn to send messages to agents and process responses
        - Implement proper error handling for agent interactions
        - Work with Azure AI Agents messaging API
        - Handle thread state management for persistent conversations
        
        IMPLEMENTATION STEPS:
        
        Step 1: Validate agent state
        - Check if self.orchestrator.agent_id exists
        - If not, raise ValueError with message: "Orchestrator agent not created. Call create_agents() first."
        
        Step 2: Handle thread management
        - Check if thread_id is provided AND exists in self.active_threads
        - If yes: Use the existing thread from self.active_threads[thread_id]
        - If no: Create a new thread using self.client.threads.create()
        - Store the new thread in self.active_threads using thread.id as key
        
        Step 3: Send user message
        - Use self.client.messages.create() with parameters:
          * thread_id: thread.id
          * role: MessageRole.USER
          * content: message (the parameter passed to this method)
        
        Step 4: Execute agent run
        - Use self.client.runs.create_and_process() with parameters:
          * thread_id: thread.id
          * agent_id: self.orchestrator.agent_id
        - Store the result in a variable called 'run'
        
        Step 5: Handle run failures
        - Check if run.status == "failed"
        - If failed, raise RuntimeError with message: f"Agent run failed: {run.last_error}"
        
        Step 6: Retrieve agent response
        - Use self.client.messages.list() with parameters:
          * thread_id: thread.id
          * order: ListSortOrder.DESCENDING (to get newest messages first)
        - Initialize agent_response = "No response received"
        - Loop through messages to find the first agent response:
          * Check if msg.role == MessageRole.AGENT
          * Check if msg.content exists
          * Get first content item: content_item = msg.content[0]
          * Check if content_item.get('type') == 'text' and 'text' in content_item
          * If valid, extract: agent_response = content_item['text']['value']
          * Break out of loop once found
        
        Step 7: Return structured response
        - Return a dictionary with:
          * "response": agent_response
          * "thread_id": thread.id
          * "run_status": run.status
        
        Args:
            message (str): The user message to send to the orchestrator
            thread_id (Optional[str]): Existing thread ID for conversation continuity
            
        Returns:
            Dict[str, Any]: Response containing agent reply, thread ID, and run status
            
        Raises:
            ValueError: If orchestrator agent not created
            RuntimeError: If agent run fails
        """
        
        # TODO: Step 1 - Validate that the orchestrator agent has been created
        # Hint: Check if self.orchestrator.agent_id exists, raise ValueError if not
        
        # TODO: Step 2 - Handle thread management (get existing or create new)
        # Hint: Check thread_id and self.active_threads, use self.client.threads.create() for new threads
        
        # TODO: Step 3 - Send the user message to the thread
        # Hint: Use self.client.messages.create() with correct parameters
        
        # TODO: Step 4 - Execute the agent run
        # Hint: Use self.client.runs.create_and_process() with thread_id and agent_id
        
        # TODO: Step 5 - Check for run failures and handle errors
        # Hint: Check run.status and raise RuntimeError if failed
        
        # TODO: Step 6 - Retrieve and parse the agent's response
        # Hint: Use self.client.messages.list(), loop through to find agent response
        
        # TODO: Step 7 - Return the structured response dictionary
        # Hint: Return dict with "response", "thread_id", and "run_status" keys
        
        pass  # Remove this line when you implement the method
    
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