# 🔧 MetafyPlumb - AI Plumbing Assistant

<p align="center">
    <img alt="logo" src="img/metafyplumb_logo.png" width=800 />
    <h1 align="center">🔧 MetafyPlumb 🔧</h1>
    <h3 align="center">Professional AI Plumbing Assistant with Multi-Modal Capabilities</h3>
</p>

<div align="center">

[![Python 3.12](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.2.60+-green.svg)](https://langchain-ai.github.io/langgraph/)
[![Chainlit](https://img.shields.io/badge/Chainlit-1.3.2+-orange.svg)](https://chainlit.ai/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

[🚀 Quick Start](#-quick-start) • [🏗️ Architecture](#️-architecture) • [🔧 Setup](#-setup) • [📖 Documentation](#-documentation)

</div>

---

## 🚀 Overview

**MetafyPlumb** is an advanced AI assistant specifically designed for the plumbing industry. It provides expert guidance on plumbing products, installation procedures, technical specifications, and troubleshooting through multiple communication channels including WhatsApp and web interfaces.

Built with modern AI technologies like LangGraph, LangChain, and Qdrant, this project demonstrates building production-ready AI agents with multiple capabilities including text, voice, image processing, and intelligent document retrieval.

## ✨ Key Features

- **🤖 Multi-Modal AI**: Text, voice, and image processing capabilities
- **📚 Advanced RAG System**: Two-level document retrieval for product information and technical specs
- **💬 WhatsApp Integration**: Direct communication through WhatsApp Business API
- **🌐 Web Interface**: Chainlit-based web interface with streaming responses
- **🧠 Memory Management**: Long-term and short-term memory for contextual conversations
- **📄 Document Intelligence**: PDF processing and intelligent document analysis
- **🔍 Product Knowledge**: Comprehensive database of plumbing products and specifications
- **🎯 Technical Expertise**: Specialized knowledge in plumbing systems and installations

## 🏗️ Architecture

MetafyPlumb is built using modern AI technologies:

- **LangGraph**: Core workflow engine for complex conversation flows
- **LangChain**: Framework for building AI applications
- **Qdrant**: Vector database for document storage and retrieval
- **Groq/OpenAI**: LLM providers for natural language processing
- **ElevenLabs**: Text-to-speech capabilities
- **Together AI**: Image generation and analysis
- **FastAPI**: Backend API for WhatsApp integration

## 🚀 Quick Start

### Prerequisites

- **Python 3.12+** (required)
- **Docker & Docker Compose** (for full deployment)
- **API Keys** for AI services (see [Configuration](#-configuration))

### 🐳 Quick Start with Docker (Recommended)

```bash
# 1. Clone the repository
git clone <your-repository-url>
cd metafyplumb-ai-assistant

# 2. Copy environment template
cp env_template.txt .env

# 3. Edit .env with your API keys (see Configuration section)

# 4. Run with Docker Compose
make metafyplumb-run

# 5. Access the application
# Chainlit Web Interface: http://localhost:8000
# Qdrant Dashboard: http://localhost:6333/dashboard
# FastAPI Docs: http://localhost:8080/docs
```

### 🐍 Local Development Setup

```bash
# 1. Clone the repository
git clone <your-repository-url>
cd metafyplumb-ai-assistant

# 2. Install uv (Python package manager)
# Windows: pip install uv
# macOS/Linux: curl -LsSf https://astral.sh/uv/install.sh | sh

# 3. Create virtual environment and install dependencies
uv venv .venv
uv pip install -e .

# 4. Copy environment template
cp env_template.txt .env

# 5. Edit .env with your API keys

# 6. Run the Chainlit app
chainlit run src/ai_companion/interfaces/chainlit/app.py --port 8000
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file based on `env_template.txt` with your API keys:

```bash
# AI Model Providers
CHAT_MODEL_PROVIDER=groq  # or openai
GROQ_API_KEY=your_groq_key_here
OPENAI_API_KEY=your_openai_key_here

# Voice and Image Services
ELEVENLABS_API_KEY=your_elevenlabs_key_here
ELEVENLABS_VOICE_ID=your_elevenlabs_voice_id_here
TOGETHER_API_KEY=your_together_key_here

# Vector Database (Qdrant)
QDRANT_API_KEY=your_qdrant_key_here
QDRANT_URL=your_qdrant_url_here
QDRANT_PORT=6333
QDRANT_HOST=your_qdrant_host_here

# WhatsApp Integration (optional for basic usage)
WHATSAPP_TOKEN=your_whatsapp_token_here
WHATSAPP_PHONE_NUMBER_ID=your_phone_number_id_here
```

### Getting API Keys

1. **Groq**: [Console](https://console.groq.com/) → API Keys
2. **OpenAI**: [Platform](https://platform.openai.com/) → API Keys
3. **ElevenLabs**: [Dashboard](https://elevenlabs.io/) → Profile → API Key
4. **Together AI**: [Console](https://www.together.ai/) → Settings → API Keys
5. **Qdrant**: [Cloud](https://login.cloud.qdrant.io/) → Create Cluster → API Key

## 📖 Documentation

- [🚀 Getting Started Guide](docs/GETTING_STARTED.md) - Detailed setup instructions
- [🏗️ Project Architecture](project_architecture_diagram.md) - System design overview
- [🔗 Component Interaction](component_interaction_diagram.md) - How components work together
- [☁️ GCP Setup](docs/gcp_setup.md) - Cloud deployment instructions
- [🐛 Python Path Issues](docs/PYTHON_PATH_ISSUE.md) - Troubleshooting common issues

## 🏃‍♂️ Running the Application

### Available Commands

```bash
# Docker Commands
make metafyplumb-build    # Build Docker images
make metafyplumb-run      # Start all services
make metafyplumb-stop     # Stop all services
make metafyplumb-delete   # Remove all containers and data

# Development Commands
make format-fix           # Auto-format code
make lint-fix            # Fix linting issues
make format-check        # Check code formatting
make lint-check          # Check code quality
```

### Service Endpoints

| Service | URL | Description |
|---------|-----|-------------|
| **Chainlit Web App** | http://localhost:8000 | Main AI assistant interface |
| **Qdrant Dashboard** | http://localhost:6333/dashboard | Vector database management |
| **FastAPI Docs** | http://localhost:8080/docs | WhatsApp API documentation |

## 🏢 Use Cases

MetafyPlumb is designed for:

- **Plumbing Contractors**: Quick access to product specifications and installation guides
- **Technical Support**: Automated assistance for common plumbing issues
- **Sales Teams**: Product recommendations and technical information
- **Training**: Educational tool for plumbing apprentices and technicians
- **Customer Service**: 24/7 support for plumbing-related inquiries

## 🧪 Testing

```bash
# Test product retrieval
python test_product_retrieval.py

# Test LangSmith integration
python test_langsmith.py

# Test simple functionality
python simple_langsmith_test.py
```

## 🚀 Deployment

### Local Development
```bash
# Start with Docker Compose
docker-compose up -d

# Or run individual services
docker-compose up qdrant -d
chainlit run src/ai_companion/interfaces/chainlit/app.py --port 8000
```

### Cloud Deployment
```bash
# Google Cloud Run
gcloud run deploy metafyplumb --source .

# Or use the provided cloudbuild.yaml
gcloud builds submit --config cloudbuild.yaml
```

## 🤝 Contributing

We welcome contributions! Please see our contributing guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Setup
```bash
# Install pre-commit hooks
pre-commit install

# Run tests
make lint-check
make format-check
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support & Troubleshooting

### Common Issues

1. **Python Path Issues**: See [PYTHON_PATH_ISSUE.md](docs/PYTHON_PATH_ISSUE.md)
2. **API Key Errors**: Ensure all required API keys are set in `.env`
3. **Docker Issues**: Check Docker and Docker Compose are running
4. **Port Conflicts**: Ensure ports 8000, 6333, and 8080 are available

### Getting Help

- 📖 Check the [Documentation](docs/) first
- 🐛 Create an issue in this repository
- 💬 Review [Common Issues](docs/PYTHON_PATH_ISSUE.md)
- 🔍 Check the [Project Understanding](PROJECT_UNDERSTANDING.md)

## 🎯 Project Status

- ✅ **Core AI Workflow**: Complete
- ✅ **RAG System**: Complete with two-level retrieval
- ✅ **Multi-modal Support**: Text, Voice, Image
- ✅ **Memory Management**: Short-term and long-term
- ✅ **WhatsApp Integration**: Complete
- ✅ **Web Interface**: Complete
- ✅ **Documentation**: Complete
- 🔄 **Testing**: In progress
- 🔄 **Production Deployment**: In progress

---

<div align="center">

**Built with ❤️ for the plumbing industry**

[🏠 Home](#-metafyplumb---ai-plumbing-assistant) • [🚀 Quick Start](#-quick-start) • [📖 Documentation](#-documentation) • [🤝 Contributing](#-contributing)

</div>