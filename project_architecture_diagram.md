# MetafyPlumb AI Assistant - Project Architecture Flow Diagram

```mermaid
graph TB
    %% User Interfaces
    subgraph "User Interfaces"
        WA[WhatsApp User] --> WA_API[WhatsApp Cloud API]
        CL[Chainlit Web Interface] --> CL_APP[Chainlit App]
        AUDIO[Audio Input] --> CL_APP
        IMAGE[Image Input] --> CL_APP
    end

    %% API Gateway & Webhook
    subgraph "API Gateway"
        WA_API --> WEBHOOK[FastAPI Webhook Endpoint]
        WEBHOOK --> GRAPH_BUILDER[LangGraph Workflow]
    end

    %% Core LangGraph Workflow
    subgraph "LangGraph Workflow Engine"
        GRAPH_BUILDER --> START[START]
        START --> MEMORY_EXTRACT[Memory Extraction Node]
        MEMORY_EXTRACT --> DOC_PROCESS[Document Processing Node]
        DOC_PROCESS --> ROUTER[Router Node]
        ROUTER --> CONTEXT_INJECT[Context Injection Node]
        CONTEXT_INJECT --> MEMORY_INJECT[Memory Injection Node]
        MEMORY_INJECT --> RAG_DECISION[RAG Routing Decision Node]
        
        %% RAG Flow
        RAG_DECISION -->|Use RAG| RAG_LEVEL[RAG Level Decider Node]
        RAG_LEVEL -->|First Level| FIRST_RETRIEVER[First Level Retriever Node]
        RAG_LEVEL -->|Second Level| SECOND_RETRIEVER[Second Level Retriever Node]
        FIRST_RETRIEVER --> RAG_RESPONSE[RAG Enhanced Response Node]
        SECOND_RETRIEVER --> RAG_RESPONSE
        
        %% Regular Flow
        RAG_DECISION -->|No RAG| WORKFLOW_DECISION{Workflow Type}
        WORKFLOW_DECISION -->|Conversation| CONVERSATION[Conversation Node]
        WORKFLOW_DECISION -->|Image| IMAGE_NODE[Image Generation Node]
        WORKFLOW_DECISION -->|Audio| AUDIO_NODE[Audio Generation Node]
        
        %% Response Nodes
        RAG_RESPONSE --> SUMMARIZE_CHECK{Should Summarize?}
        CONVERSATION --> SUMMARIZE_CHECK
        IMAGE_NODE --> SUMMARIZE_CHECK
        AUDIO_NODE --> SUMMARIZE_CHECK
        
        SUMMARIZE_CHECK -->|Yes| SUMMARIZE[Summarize Conversation Node]
        SUMMARIZE_CHECK -->|No| END[END]
        SUMMARIZE --> END
    end

    %% Memory Systems
    subgraph "Memory Management"
        MEMORY_EXTRACT --> LTM[Long-term Memory Manager]
        LTM --> VECTOR_STORE[Qdrant Vector Store]
        MEMORY_INJECT --> VECTOR_STORE
        VECTOR_STORE --> MEMORY_CONTEXT[Memory Context]
    end

    %% Document Processing System
    subgraph "Document Processing & RAG"
        DOC_PROCESS --> PDF_MANAGER[PDF Manager]
        PDF_MANAGER --> DOC_STORE[Document Store]
        DOC_STORE --> VECTOR_STORE
        
        FIRST_RETRIEVER --> DOC_RETRIEVER[Document Retriever]
        SECOND_RETRIEVER --> DOC_RETRIEVER
        DOC_RETRIEVER --> DOC_STORE
        DOC_RETRIEVER --> DOC_CONTEXT[Document Context]
    end

    %% AI Models & Services
    subgraph "AI Models & External Services"
        GROQ[Groq LLM API]
        ELEVENLABS[ElevenLabs TTS]
        TOGETHER[Together AI Image Generation]
        WHISPER[Whisper STT]
        VISION[Llama Vision Model]
        
        CONVERSATION --> GROQ
        RAG_RESPONSE --> GROQ
        AUDIO_NODE --> ELEVENLABS
        IMAGE_NODE --> TOGETHER
        AUDIO_INPUT --> WHISPER
        IMAGE_INPUT --> VISION
    end

    %% State Management
    subgraph "State Management"
        SQLITE[SQLite Checkpointer]
        STATE[AICompanionState]
        
        GRAPH_BUILDER --> SQLITE
        SQLITE --> STATE
        STATE --> GRAPH_BUILDER
    end

    %% Scheduling & Context
    subgraph "Scheduling System"
        SCHEDULE_GEN[Schedule Context Generator]
        SCHEDULE_GEN --> CURRENT_ACTIVITY[Current Activity Context]
        CONTEXT_INJECT --> SCHEDULE_GEN
    end

    %% Response Handling
    subgraph "Response Processing"
        RESPONSE_HANDLER[Response Handler]
        END --> RESPONSE_HANDLER
        
        RESPONSE_HANDLER -->|Text| TEXT_RESPONSE[Text Response]
        RESPONSE_HANDLER -->|Audio| AUDIO_RESPONSE[Audio Response]
        RESPONSE_HANDLER -->|Image| IMAGE_RESPONSE[Image Response]
        
        TEXT_RESPONSE --> WA_API
        AUDIO_RESPONSE --> WA_API
        IMAGE_RESPONSE --> WA_API
        
        TEXT_RESPONSE --> CL_APP
        AUDIO_RESPONSE --> CL_APP
        IMAGE_RESPONSE --> CL_APP
    end

    %% Deployment
    subgraph "Deployment"
        DOCKER[Docker Container]
        CLOUD_RUN[Google Cloud Run]
        CLOUD_BUILD[Cloud Build]
        
        DOCKER --> CLOUD_RUN
        CLOUD_BUILD --> DOCKER
    end

    %% Styling
    classDef userInterface fill:#e1f5fe
    classDef workflow fill:#f3e5f5
    classDef memory fill:#e8f5e8
    classDef ai fill:#fff3e0
    classDef deployment fill:#fce4ec
    
    class WA,CL,AUDIO,IMAGE userInterface
    class GRAPH_BUILDER,START,MEMORY_EXTRACT,DOC_PROCESS,ROUTER,CONTEXT_INJECT,MEMORY_INJECT,RAG_DECISION,RAG_LEVEL,FIRST_RETRIEVER,SECOND_RETRIEVER,RAG_RESPONSE,WORKFLOW_DECISION,CONVERSATION,IMAGE_NODE,AUDIO_NODE,SUMMARIZE_CHECK,SUMMARIZE,END workflow
    class LTM,VECTOR_STORE,MEMORY_CONTEXT,SQLITE,STATE memory
    class GROQ,ELEVENLABS,TOGETHER,WHISPER,VISION ai
    class DOCKER,CLOUD_RUN,CLOUD_BUILD deployment
```

## Key Components Overview

### 1. **User Interfaces**
- **WhatsApp Integration**: Direct messaging through WhatsApp Cloud API
- **Chainlit Web Interface**: Web-based chat interface with audio/image support
- **Multi-modal Input**: Text, audio, and image processing capabilities

### 2. **Core Workflow Engine (LangGraph)**
- **State Management**: Persistent conversation state with SQLite checkpointer
- **Router Node**: Determines response type (conversation, image, audio)
- **RAG Integration**: Two-level document retrieval system
- **Memory System**: Long-term memory with Qdrant vector store

### 3. **AI Models & Services**
- **Groq**: Primary LLM for text generation (Llama 3.3)
- **ElevenLabs**: Text-to-speech synthesis
- **Together AI**: Image generation (FLUX models)
- **Whisper**: Speech-to-text transcription
- **Llama Vision**: Image analysis and understanding

### 4. **Document Processing & RAG**
- **PDF Manager**: Processes and chunks PDF documents
- **Vector Store**: Qdrant-based document storage and retrieval
- **Two-level Retrieval**: Product info (Level 1) vs Technical specs (Level 2)

### 5. **Memory Systems**
- **Long-term Memory**: Vector-based memory storage and retrieval
- **Short-term Memory**: SQLite-based conversation state
- **Memory Analysis**: AI-powered importance filtering

### 6. **Deployment**
- **Docker Containerization**: Portable deployment
- **Google Cloud Run**: Serverless deployment
- **Cloud Build**: Automated CI/CD pipeline

## Data Flow

1. **Input Processing**: User sends message via WhatsApp or Chainlit
2. **Workflow Execution**: LangGraph processes through decision nodes
3. **Context Enrichment**: Memory and document context injection
4. **AI Generation**: Appropriate AI models generate responses
5. **Response Delivery**: Multi-modal responses sent back to user
6. **State Persistence**: Conversation state saved for continuity

## Key Features

- **Multi-modal Communication**: Text, voice, and image support
- **Intelligent Routing**: AI-powered workflow decision making
- **RAG Enhancement**: Document-aware responses
- **Memory Persistence**: Long-term and short-term memory systems
- **Production Ready**: Docker deployment with monitoring
- **Scalable Architecture**: Cloud-native design 