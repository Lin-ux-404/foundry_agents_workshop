
import asyncio
from azure.identity.aio import AzureCliCredential
from agent_framework.azure import AzureAIAgentClient
import os
from dotenv import load_dotenv

load_dotenv()

"""
TODO:
This is a basic example of using the AzureAIAgentClient to create an agent that can answer questions.
The prompt defines the rules and behavior of the agent. The input is the question you want to ask the agent.
Try changing the prompt and input to see how the agent responds.
"""

prompt = "You are a helpful assistant."
input = "What is the capital of Canada?"

async def run_basic_agent() -> None:

    async with AzureAIAgentClient(
        async_credential=AzureCliCredential(),
        project_endpoint=os.getenv("FOUNDRY_PROJECT_ENDPOINT"),
        model_deployment_name=os.getenv("MODEL_DEPLOYMENT_NAME")
    ).create_agent(
        instructions=prompt,
    ) as agent:
        query = input
        print(f"User: {query}")
        result = await agent.run(query)
        print(f"Agent: {result}\n")


async def main() -> None:
    print("=== Basic Assistants Chat Client Agent Example ===")

    await run_basic_agent()


if __name__ == "__main__":
    asyncio.run(main())