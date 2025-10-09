# Copyright (c) Microsoft. All rights reserved.

import asyncio
import os
from typing import Dict, List, Optional
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from azure.identity.aio import AzureCliCredential
from agent_framework.azure import AzureAIAgentClient
from agent_framework import AgentThread

load_dotenv()

app = FastAPI(title="AI Chat Agent API", description="Simple chat interface with Azure AI Agent")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class ChatMessage(BaseModel):
    message: str
    thread_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    thread_id: str

# Store active threads in memory (in production, use a proper database)
active_threads: Dict[str, AgentThread] = {}

@app.get("/")
async def root():
    return {"message": "AI Chat Agent API is running"}

@app.post("/chat", response_model=ChatResponse)
async def chat(chat_message: ChatMessage):
    """
    Handle chat messages and return AI agent responses
    """
    try:
        async with AzureAIAgentClient(
            async_credential=AzureCliCredential(),
            project_endpoint=os.getenv("FOUNDRY_PROJECT_ENDPOINT"),
            model_deployment_name=os.getenv("MODEL_DEPLOYMENT_NAME")
        ).create_agent(
            instructions="You are a helpful and friendly assistant. Engage in natural conversation with the user. Be conversational, informative, and maintain context throughout the chat.",
        ) as agent:
            
            # Get or create thread
            if chat_message.thread_id and chat_message.thread_id in active_threads:
                thread = active_threads[chat_message.thread_id]
            else:
                thread = agent.get_new_thread()
                if thread.service_thread_id:
                    active_threads[thread.service_thread_id] = thread
            
            # Run the agent with the user's message
            result = await agent.run(chat_message.message, thread=thread)
            
            # Store thread ID for future use
            thread_id = thread.service_thread_id
            if thread_id:
                active_threads[thread_id] = thread
            
            return ChatResponse(
                response=result.text,
                thread_id=thread_id or "new"
            )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing chat: {str(e)}")

@app.delete("/chat/{thread_id}")
async def clear_thread(thread_id: str):
    """
    Clear a specific chat thread
    """
    if thread_id in active_threads:
        del active_threads[thread_id]
        return {"message": f"Thread {thread_id} cleared successfully"}
    else:
        raise HTTPException(status_code=404, detail="Thread not found")

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
