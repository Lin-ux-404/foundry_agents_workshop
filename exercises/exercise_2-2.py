import asyncio
from pathlib import Path

from agent_framework import ChatAgent, HostedFileSearchTool, HostedVectorStoreContent
from agent_framework.azure import AzureAIAgentClient
from azure.ai.agents.models import FileInfo, VectorStore
from azure.identity.aio import AzureCliCredential
import os

from dotenv import load_dotenv

load_dotenv()

"""
Azure AI Agent with Vector Store Example

This sample demonstrates how to create an Azure AI agent that uses a vector store
with documents from the data folder for file search capabilities.
"""


USER_INPUTS = [
    "What are the available benefit options?",
    "What is covered in the employee handbook?",
]


async def main() -> None:
    """Main function demonstrating Azure AI agent with vector store capabilities."""
    client = AzureAIAgentClient(
        async_credential=AzureCliCredential(),
        project_endpoint=os.getenv("FOUNDRY_PROJECT_ENDPOINT"),
        model_deployment_name=os.getenv("MODEL_DEPLOYMENT_NAME")
    )
    
    uploaded_files: list[FileInfo] = []
    vector_store: VectorStore | None = None

    try:
        # 1. Upload all files from the data folder
        data_folder = Path(__file__).parent.parent / "data"
        print(f"Uploading files from: {data_folder}")
        
        # Get all PDF files in the data folder
        pdf_files = list(data_folder.glob("*.pdf"))
        
        if not pdf_files:
            print("No PDF files found in the data folder")
            return
        
        # Upload each file
        for pdf_file in pdf_files:
            print(f"Uploading: {pdf_file.name}")
            file = await client.project_client.agents.files.upload_and_poll(
                file_path=str(pdf_file), purpose="assistants"
            )
            uploaded_files.append(file)
            print(f"Uploaded {pdf_file.name}, file ID: {file.id}")

        # 2. Create vector store with all uploaded files
        file_ids = [file.id for file in uploaded_files]
        vector_store = await client.project_client.agents.vector_stores.create_and_poll(
            file_ids=file_ids, name="alliander_documents_vectorstore"
        )
        print(f"Created vector store with {len(file_ids)} files, vector store ID: {vector_store.id}")

        # 3. Create file search tool with the vector store
        file_search_tool = HostedFileSearchTool(
            inputs=[HostedVectorStoreContent(vector_store_id=vector_store.id)]
        )

        # 4. Create an agent with file search capabilities
        async with ChatAgent(
            chat_client=client,
            name="DocumentSearchAgent",
            instructions=(
                """You are a helpful assistant that can search through uploaded company documents 
                to answer questions about benefits, policies, and employee information. 
                Always cite the specific documents you used to find the answer."""
            ),
            tools=file_search_tool,
        ) as agent:
            print("=== Azure AI Agent with Vector Store ===")
            print("This agent can search through company documents to help you find relevant information.\n")

            # 5. Simulate conversation with the agent
            for user_input in USER_INPUTS:
                print(f"User: {user_input}")
                print("Agent: ", end="", flush=True)

                # Stream the response for better user experience
                async for chunk in agent.run_stream(user_input):
                    if chunk.text:
                        print(chunk.text, end="", flush=True)
                print("\n" + "=" * 50 + "\n")

    finally:
        # 6. Cleanup: Delete the vector store and files
        try:
            if vector_store is not None:
                print(f"Deleting vector store: {vector_store.id}")
                await client.project_client.agents.vector_stores.delete(vector_store.id)
            
            for file in uploaded_files:
                print(f"Deleting file: {file.id}")
                await client.project_client.agents.files.delete(file.id)
                
        except Exception as e:
            print(f"Cleanup error (ignoring): {e}")
            # Ignore cleanup errors to avoid masking issues
            pass
        finally:
            await client.close()


if __name__ == "__main__":
    asyncio.run(main())