# MetafyPlumb AI Assistant - Complete Project Understanding

## Project Overview

**MetafyPlumb** is an advanced AI plumbing assistant that provides expert guidance on plumbing products, installations, and technical specifications through multiple communication channels. It's designed as a comprehensive production-ready AI assistant for the plumbing industry.ct that demonstrates building production-ready AI agents with multiple capabilities.

## Core Architecture

### 1. **Multi-Modal AI Agent**
The project implements a sophisticated AI agent with the following capabilities:
- **Text Conversations**: Natural language processing and generation
- **Voice Processing**: Speech-to-text and text-to-speech capabilities
- **Image Understanding**: Image analysis and generation
- **Document Intelligence**: RAG (Retrieval-Augmented Generation) with PDF processing

### 2. **LangGraph Workflow Engine**
The core of the system is built on LangGraph, providing:
- **Stateful Conversations**: Persistent conversation state across sessions
- **Intelligent Routing**: AI-powered decision making for response types
- **Modular Design**: Separate nodes for different functionalities
- **Streaming Support**: Real-time response generation

## Key Components Deep Dive

### **User Interfaces**

#### WhatsApp Integration (`src/ai_companion/interfaces/whatsapp/`)
- **Webhook Endpoint**: FastAPI-based webhook for WhatsApp Cloud API
- **Multi-modal Support**: Handles text, audio, and image messages
- **Media Processing**: Downloads and processes WhatsApp media
- **Response Handling**: Sends appropriate response types back to users

#### Chainlit Web Interface (`src/ai_companion/interfaces/chainlit/`)
- **Web-based Chat**: Modern chat interface with streaming responses
- **Audio Support**: Real-time audio input and output
- **Image Upload**: Image analysis and generation capabilities
- **State Management**: Session-based conversation persistence

### **Core Workflow Nodes** (`src/ai_companion/graph/nodes.py`)

#### **Router Node**
- Analyzes user messages to determine response type
- Routes to conversation, image generation, or audio generation
- Uses AI to make intelligent routing decisions

#### **Memory Management Nodes**
- **Memory Extraction**: Analyzes messages for important information
- **Memory Injection**: Retrieves relevant memories for context
- **Long-term Storage**: Uses Qdrant vector database for persistent memory

#### **RAG (Retrieval-Augmented Generation) Nodes**
- **Document Processing**: Automatically processes PDF documents
- **Two-level Retrieval**: 
  - First Level: Product information and recommendations
  - Second Level: Technical specifications and installation guides
- **RAG Routing**: AI-powered decision on when to use document retrieval
- **Enhanced Responses**: Combines document context with conversation

#### **Response Generation Nodes**
- **Conversation Node**: Standard text-based responses
- **Image Node**: Generates images based on conversation context
- **Audio Node**: Converts responses to speech
- **RAG Enhanced Node**: Responses with document citations

### **AI Models & Services**

#### **Language Models** (`src/ai_companion/graph/utils/helpers.py`)
- **Primary LLM**: Groq with Llama 3.3-70B for text generation
- **Small LLM**: Gemma2-9B for lighter tasks
- **Vision Model**: Llama 3.2-90B Vision for image understanding

#### **Speech Processing** (`src/ai_companion/modules/speech/`)
- **Text-to-Speech**: ElevenLabs integration for natural voice synthesis
- **Speech-to-Text**: Whisper model for audio transcription
- **Voice Configuration**: Customizable voice settings and models

#### **Image Processing** (`src/ai_companion/modules/image/`)
- **Image Generation**: Together AI FLUX models for image creation
- **Image Analysis**: Vision models for understanding uploaded images
- **Scenario Creation**: AI-generated image prompts from conversation context

### **Memory Systems**

#### **Long-term Memory** (`src/ai_companion/modules/memory/long_term/`)
- **Vector Store**: Qdrant-based memory storage
- **Memory Analysis**: AI-powered importance filtering
- **Relevance Search**: Semantic search for retrieving relevant memories
- **Memory Formatting**: Structured memory storage and retrieval

#### **Short-term Memory**
- **SQLite Checkpointer**: LangGraph state persistence
- **Conversation History**: Maintains context across sessions
- **State Management**: Comprehensive state tracking

### **Document Processing** (`src/ai_companion/modules/documents/`)

#### **PDF Management**
- **Automatic Processing**: Monitors and processes new PDF documents
- **Chunking Strategy**: Intelligent document segmentation
- **Metadata Extraction**: Page numbers, sections, document types
- **Vector Storage**: Embeddings for semantic search

#### **Document Retrieval**
- **Multi-level Search**: Different retrieval strategies for different query types
- **Relevance Scoring**: Filtering based on semantic similarity
- **Citation Generation**: Automatic source attribution
- **Context Formatting**: Structured document context for LLM

### **Scheduling & Context** (`src/ai_companion/modules/schedules/`)
- **Activity Context**: Dynamic context based on time and schedule
- **Personality Enhancement**: Contextual personality adjustments
- **Real-time Updates**: Current activity injection into conversations

## Configuration & Settings

### **Environment Variables** (`env_template.txt`)
The project requires several API keys and configuration:
- **Groq API**: For LLM access
- **ElevenLabs API**: For text-to-speech
- **Together AI API**: For image generation
- **Qdrant**: For vector database
- **WhatsApp**: For messaging integration
- **LangSmith**: For monitoring and tracing

### **Model Configuration** (`src/ai_companion/settings.py`)
- **Model Selection**: Configurable model names and parameters
- **Memory Settings**: Top-K retrieval, summary triggers
- **Document Settings**: Chunk sizes, overlap, relevance thresholds
- **Processing Limits**: Message analysis limits and thresholds

## Deployment Architecture

### **Containerization** (`Dockerfile`)
- **Base Image**: Python 3.12 with UV package manager
- **Dependencies**: All required system and Python packages
- **Volume Mounts**: Persistent storage for data
- **Port Exposure**: FastAPI server on port 8080

### **Cloud Deployment** (`cloudbuild.yaml`)
- **Google Cloud Run**: Serverless deployment
- **Resource Allocation**: 4GB memory, 1-1 instances
- **Secret Management**: Secure API key storage
- **Volume Mounts**: In-memory storage for short-term memory
- **Auto-scaling**: Based on demand

### **Development Setup** (`docker-compose.dev.yml`)
- **Local Development**: Easy local testing and development
- **Service Composition**: All required services in one setup
- **Volume Mapping**: Local file system access

## Data Flow

### **Message Processing Flow**
1. **Input Reception**: WhatsApp webhook or Chainlit interface receives message
2. **Media Processing**: Audio/images are processed and transcribed/analyzed
3. **Workflow Execution**: LangGraph processes through decision nodes
4. **Context Enrichment**: Memory and document context are injected
5. **AI Generation**: Appropriate AI models generate responses
6. **Response Delivery**: Multi-modal responses sent back to user
7. **State Persistence**: Conversation state saved for continuity

### **RAG Flow**
1. **Query Analysis**: User query is analyzed for document needs
2. **Level Decision**: AI decides between first-level (product info) or second-level (technical specs)
3. **Document Retrieval**: Relevant documents are searched and retrieved
4. **Context Integration**: Document context is formatted and injected
5. **Enhanced Response**: LLM generates response with document citations

### **Memory Flow**
1. **Memory Extraction**: Each message is analyzed for important information
2. **Importance Filtering**: AI determines if information should be stored
3. **Vector Storage**: Important memories are stored in Qdrant
4. **Retrieval**: Relevant memories are retrieved based on conversation context
5. **Context Injection**: Memories are formatted and injected into responses

## Key Features

### **Multi-modal Communication**
- **Text**: Natural language conversations
- **Voice**: Audio input/output with natural speech synthesis
- **Images**: Image analysis and generation capabilities
- **Documents**: PDF processing and intelligent retrieval

### **Intelligent Decision Making**
- **AI-powered Routing**: Automatic workflow type determination
- **RAG Integration**: Smart document retrieval when needed
- **Memory Management**: Intelligent memory storage and retrieval
- **Context Awareness**: Dynamic context based on time and activity

### **Production Readiness**
- **Monitoring**: LangSmith integration for tracing and debugging
- **Error Handling**: Comprehensive error handling and fallbacks
- **Scalability**: Cloud-native architecture with auto-scaling
- **Security**: Secure API key management and validation

### **Developer Experience**
- **Modular Design**: Clean separation of concerns
- **Type Safety**: Comprehensive type hints and validation
- **Documentation**: Detailed code documentation and examples
- **Testing**: Development notebooks and testing utilities

## Course Structure

The project is designed as a comprehensive course with 6 lessons:

1. **Project Overview**: Architecture and tech stack understanding
2. **LangGraph Workflows**: Building complex AI workflows
3. **Memory Systems**: Short-term and long-term memory implementation
4. **Voice Processing**: STT and TTS pipeline development
5. **Vision & Images**: Image analysis and generation
6. **WhatsApp Integration**: Production deployment and messaging

## Technical Highlights

### **Advanced LangGraph Patterns**
- **Conditional Edges**: Dynamic workflow routing based on AI decisions
- **State Management**: Comprehensive state tracking across nodes
- **Streaming Support**: Real-time response generation
- **Checkpointing**: Persistent conversation state

### **RAG Implementation**
- **Two-level Retrieval**: Sophisticated document search strategies
- **AI-powered Routing**: Intelligent decision on when to use RAG
- **Citation System**: Automatic source attribution
- **Context Integration**: Seamless document context injection

### **Memory Architecture**
- **Hybrid Memory**: Short-term (SQLite) + Long-term (Vector DB)
- **Importance Filtering**: AI-powered memory selection
- **Semantic Search**: Context-aware memory retrieval
- **Memory Formatting**: Structured memory storage

### **Production Deployment**
- **Serverless Architecture**: Google Cloud Run deployment
- **Container Orchestration**: Docker-based deployment
- **CI/CD Pipeline**: Automated build and deployment
- **Monitoring Integration**: LangSmith tracing and debugging

This project represents a comprehensive implementation of modern AI agent architecture, combining multiple AI capabilities with production-ready deployment and a focus on user experience. 