import asyncio

from agent_framework import ChatAgent, HostedFileSearchTool
from agent_framework.azure import AzureAIAgentClient

from azure.identity.aio import AzureCliCredential
import os

from dotenv import load_dotenv

load_dotenv()

"""
Azure AI Agent with Azure AI Search Example

This sample demonstrates how to create an Azure AI agent that uses Azure AI Search
"""


USER_INPUTS = [
   "What company values does Contoso Electronics emphasize?",
]


async def main() -> None:
    """Main function demonstrating Azure AI agent with Azure AI Search capabilities."""
    # 1. Create Azure AI Search tool using HostedFileSearchTool
    # The tool will automatically use the default Azure AI Search connection from your project
    
    #TODO: this doesn't work, need to figure out why
    azure_ai_search_tool = HostedFileSearchTool(
        additional_properties={
            "index_name": os.getenv("AI_SEARCH_INDEX_NAME"),  # Name of your search index
            "query_type": "vector_simple_hybrid",  # Use simple search
            "top_k": 5,  # Get more comprehensive results
        },
    )

    print(azure_ai_search_tool.to_dict())

    print(azure_ai_search_tool)
    # 2. Use AzureAIAgentClient as async context manager for automatic cleanup
    async with (
        AzureAIAgentClient(
        async_credential=AzureCliCredential(),
        project_endpoint=os.getenv("FOUNDRY_PROJECT_ENDPOINT"),
        model_deployment_name=os.getenv("MODEL_DEPLOYMENT_NAME")
        ) as client,
        ChatAgent(
            chat_client=client,
            name="DocumentSearchAgent",
            instructions=(
                """You are a helpful assistant that helps users answer questions using the documents you have access to. 
                Always list the sources you used to find the answer."""
            ),
            tools=azure_ai_search_tool,
        ) as agent,
    ):
        print("=== Azure AI Agent with Azure AI Search ===")
        print("This agent can search through data to help you find relevant information.\n")

        # 3. Simulate conversation with the agent
        for user_input in USER_INPUTS:
            print(f"User: {user_input}")
            print("Agent: ", end="", flush=True)

            # Stream the response for better user experience
            async for chunk in agent.run_stream(user_input):
                if chunk.text:
                    print(chunk.text, end="", flush=True)
            print("\n" + "=" * 50 + "\n")


if __name__ == "__main__":
    asyncio.run(main())