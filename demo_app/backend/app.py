# Copyright (c) Microsoft. All rights reserved.

import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import agents_router, chat_router

load_dotenv()

app = FastAPI(
    title="Alliander Multi-Agent API", 
    description="Multi-agent system for Alliander customer service with orchestrator, data search, and compensation calculator agents"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(agents_router)
app.include_router(chat_router)

@app.get("/")
async def root():
    return {
        "message": "Alliander Multi-Agent API is running",
        "description": "Use /agents/create to initialize the multi-agent system, then /chat to interact",
        "agents": [
            "Orchestrator - Main coordinator agent",
            "Data Agent - Alliander knowledge base search", 
            "Compensation Calculator - Commute compensation calculations"
        ]
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
