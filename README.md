# Foundry Agent Workshop

This repository contains a curated collection of Azure AI Agent exercises along with a demo chat application that showcases the capabilities of conversational AI using the Azure AI Foundry Agents SDK. This repository was created specifically for workshop and educational purposes. It is intended to provide hands-on experience and demonstrate how conversational agents can be built and managed using Azure AI technologies.

## Disclaimer

⚠️ Please note:
This repository is not actively maintained and is provided as-is. While it may serve as a helpful reference or starting point, it is not intended for production use. Contributions, issues, or feature requests may not be addressed.

## 🚀 Project Overview

This repository contains:
- **Norebooks**: Basic Azure AI Agent examples and implementations
- **Demo App**: Full-stack chat application with FastAPI backend and React frontend
- **Reference Materials**: Links to Microsoft learning resources and frameworks


## 📚 Exercises

The `Notebooks/` directory contains progressive examples organized into two learning tracks:

### 🎯 Day 1: Core Agent Development
Progressive hands-on exercises building from basic concepts to advanced multi-agent systems:

1. **[Exercise 1: Agent Client Setup](Notebooks/Day1/exercise_1_agent_client.ipynb)**
   - Initialize Azure AI Agents client
   - Configure authentication and project connections
   - Basic client operations and validation

2. **[Exercise 2: First Agent Creation](Notebooks/Day1/exercise_2_first_agent.ipynb)**
   - Create your first AI agent
   - Configure agent instructions and behavior
   - Test basic agent interactions

3. **[Exercise 3: Custom Functions](Notebooks/Day1/exercise_3_custom_function.ipynb)**
   - Implement custom tools and functions
   - Integrate external APIs and services
   - Advanced agent capabilities

4. **[Exercise 4: Multi-Agent Systems](Notebooks/Day1/exercise_4_multi_agent.ipynb)**
   - Build coordinated multi-agent workflows
   - Agent orchestration and communication
   - Complex task delegation patterns

5. **[Exercise 5: Complete Demo Application](Notebooks/Day1/exercise_5_demo_app.ipynb)** 🚀
   - **Comprehensive multi-agent system implementation**
   - Specialized agents (DataAgent, CompensationCalculatorAgent)
   - Orchestrator coordination and chat management
   - Full-stack integration with testing procedures

### 🎯 Day 2: Production & Evaluation
Advanced topics for production-ready AI agent systems:

6. **[AI Foundry Evaluations](Notebooks/Day2/AI_Foundry_Evaluations.ipynb)**
   - Performance evaluation frameworks
   - Quality metrics and assessment
   - Automated testing strategies

7. **[AI Foundry Tracing](Notebooks/Day2/AI_Foundry_Tracing.ipynb)**
   - Monitoring and observability
   - Debug agent conversations and flows
   - Production monitoring best practices


## 🎯 Demo Application

### Features
- 🤖 **AI-Powered Chat**: Azure AI Agent with conversational capabilities
- 💬 **Persistent Threads**: Maintains conversation context across messages
- 🎨 **Modern UI**: Beautiful React interface with responsive design
- ⚡ **Real-time**: Instant messaging with typing indicators
- 🧹 **Session Management**: Clear chat and thread management

### Quick Start

#### Prerequisites
- Python 3.8+
- Node.js 14+
- Azure CLI (`az login` required)
- Azure AI project credentials

#### Setting up your environment

1. **Set up environment variables:**
   ```bash
   # Copy the sample environment file
   cp .env.example .env
   ```

2. **Edit the `.env` file with your Azure credentials:**
   ```env
   FOUNDRY_PROJECT_ENDPOINT=your_azure_project_endpoint
   MODEL_DEPLOYMENT_NAME=your_model_deployment_name
   ```

3. **Authenticate with Azure CLI:**
   ```bash
   az login
   ```

#### Running the Demo

**1. Start the Backend:**
```bash
cd ./demo_app/backend/
pip install -r requirements.txt
python app.py
```

**2. Start the Frontend:**
```bash
cd ./demo_app/frontend/
npm install
npm start
```

**3. Access the Application:**
Open your browser and navigate to `http://localhost:3000`

To run an exercise:
```bash
python ./exercises/exercise_1.py
```


## 📖 References

This project is built using Microsoft's AI Agent framework and learning materials:

- [Microsoft Learn AI Agents](https://github.com/MicrosoftLearning/mslearn-ai-agents/tree/main)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Azure AI Services Documentation](https://docs.microsoft.com/en-us/azure/ai-services/)
- [Azure AI Agents client library for Python - version 1.1.0](https://learn.microsoft.com/en-us/python/api/overview/azure/ai-agents-readme?view=azure-python)


## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
