# Foundry Agent Workshop

This repository contains a curated collection of Azure AI Agent exercises along with a demo chat application that showcases the capabilities of conversational AI using the Azure AI Foundry Agents SDK. This repository was created specifically for workshop and educational purposes. It is intended to provide hands-on experience and demonstrate how conversational agents can be built and managed using Azure AI technologies.

## Disclaimer

⚠️ Please note:
This repository is not actively maintained and is provided as-is. While it may serve as a helpful reference or starting point, it is not intended for production use. Contributions, issues, or feature requests may not be addressed.

## 🚀 Project Overview

This repository contains:
- **Exercises**: Basic Azure AI Agent examples and implementations
- **Demo App**: Full-stack chat application with FastAPI backend and React frontend
- **Reference Materials**: Links to Microsoft learning resources and frameworks


## 📚 Exercises

The `exercises/` directory contains progressive examples:

1. **exercise_1.py** - Basic agent setup and simple Q&A
2. **exercise_2.py** - Thread management and context persistence
3. **exercise_2-2.py** - Advanced patterns and use cases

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
