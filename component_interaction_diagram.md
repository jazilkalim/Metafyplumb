# MetafyPlumb AI Assistant - Component Interaction Diagram

```mermaid
sequenceDiagram
    participant User as 👤 User
    participant WA as 📱 WhatsApp API
    participant CL as 🌐 Chainlit
    participant Webhook as 🔗 FastAPI Webhook
    participant Graph as 🧠 LangGraph Workflow
    participant Router as 🎯 Router Node
    participant Memory as 💾 Memory System
    participant RAG as 📚 RAG System
    participant LLM as 🤖 Groq LLM
    participant TTS as 🔊 ElevenLabs TTS
    participant STT as 🎤 Whisper STT
    participant Image as 🖼️ Image Processing
    participant Vector as 🗄️ Qdrant Vector DB
    participant SQLite as 💿 SQLite State

    %% WhatsApp Flow
    User->>WA: Send message (text/audio/image)
    WA->>Webhook: Webhook notification
    Webhook->>Graph: Process message
    
    %% Chainlit Flow
    User->>CL: Send message/audio/image
    CL->>Graph: Process message
    
    %% Core Workflow
    Graph->>Memory: Extract memories from message
    Memory->>Vector: Store important information
    Graph->>Router: Determine response type
    Router->>LLM: Analyze message intent
    LLM-->>Router: Response type decision
    
    alt Text Message
        Router->>Graph: Route to conversation
        Graph->>Memory: Inject relevant memories
        Memory->>Vector: Retrieve memories
        Vector-->>Memory: Relevant memories
        Graph->>RAG: Check if RAG needed
        RAG->>LLM: Analyze query for document needs
        LLM-->>RAG: RAG decision
        
        alt Use RAG
            RAG->>Vector: Search documents
            Vector-->>RAG: Relevant documents
            RAG->>Graph: Enhanced context
            Graph->>LLM: Generate RAG-enhanced response
        else No RAG
            Graph->>LLM: Generate standard response
        end
        
        LLM-->>Graph: Response text
        Graph->>SQLite: Save conversation state
        Graph-->>Webhook: Response
        Webhook-->>WA: Send text response
        WA-->>User: Display message
        
    else Audio Message
        Router->>Graph: Route to audio generation
        Graph->>TTS: Convert response to speech
        TTS-->>Graph: Audio buffer
        Graph->>SQLite: Save conversation state
        Graph-->>Webhook: Audio response
        Webhook-->>WA: Send audio message
        WA-->>User: Play audio
        
    else Image Message
        Router->>Graph: Route to image generation
        Graph->>Image: Generate image from context
        Image->>LLM: Create image prompt
        LLM-->>Image: Enhanced prompt
        Image-->>Graph: Generated image
        Graph->>SQLite: Save conversation state
        Graph-->>Webhook: Image response
        Webhook-->>WA: Send image
        WA-->>User: Display image
        
    end
    
    %% Audio Input Processing
    User->>CL: Send audio message
    CL->>STT: Transcribe audio
    STT-->>CL: Text transcription
    CL->>Graph: Process transcribed text
    Graph->>Router: Determine response type
    Router->>Graph: Route to conversation
    Graph->>LLM: Generate response
    LLM-->>Graph: Response text
    Graph->>TTS: Convert to speech
    TTS-->>Graph: Audio response
    Graph-->>CL: Audio response
    CL-->>User: Play audio response
    
    %% Image Input Processing
    User->>CL: Upload image
    CL->>Image: Analyze image
    Image->>LLM: Describe image content
    LLM-->>Image: Image description
    Image-->>CL: Image analysis
    CL->>Graph: Process with image context
    Graph->>Router: Determine response type
    Router->>Graph: Route to conversation
    Graph->>LLM: Generate response with image context
    LLM-->>Graph: Response text
    Graph-->>CL: Text response
    CL-->>User: Display response
    
    %% Memory Management Flow
    Graph->>Memory: Extract important info
    Memory->>LLM: Analyze message importance
    LLM-->>Memory: Importance decision
    alt Important Information
        Memory->>Vector: Store memory
        Vector-->>Memory: Memory stored
    end
    
    Graph->>Memory: Retrieve relevant memories
    Memory->>Vector: Search similar memories
    Vector-->>Memory: Relevant memories
    Memory-->>Graph: Memory context
    
    %% Document Processing Flow
    Graph->>RAG: Process new documents
    RAG->>Vector: Check for new PDFs
    Vector-->>RAG: Document status
    alt New Documents Found
        RAG->>Vector: Process and chunk documents
        Vector-->>RAG: Chunks created
        RAG->>Vector: Store document embeddings
        Vector-->>RAG: Documents indexed
    end
    
    %% State Persistence
    Graph->>SQLite: Save conversation state
    SQLite-->>Graph: State saved
    Graph->>SQLite: Load conversation state
    SQLite-->>Graph: State loaded
```

## Component Interaction Details

### **1. User Interface Layer**

#### **WhatsApp Integration**
- **Input**: Text, audio, and image messages from WhatsApp users
- **Processing**: Media download, transcription, and analysis
- **Output**: Multi-modal responses sent back to WhatsApp
- **State**: Session-based conversation persistence

#### **Chainlit Web Interface**
- **Input**: Text, audio recording, and image uploads
- **Processing**: Real-time streaming responses
- **Output**: Text, audio, and generated images
- **Features**: Session management and conversation reset

### **2. API Gateway Layer**

#### **FastAPI Webhook**
- **WhatsApp Integration**: Handles webhook verification and message processing
- **Media Management**: Downloads and processes WhatsApp media files
- **Response Handling**: Sends appropriate response types back to WhatsApp
- **Error Handling**: Comprehensive error handling and logging

### **3. Core Workflow Engine**

#### **LangGraph Workflow**
- **State Management**: Maintains conversation state across interactions
- **Node Orchestration**: Coordinates between different processing nodes
- **Streaming Support**: Real-time response generation
- **Checkpointing**: Persistent state storage

#### **Router Node**
- **Message Analysis**: Uses AI to determine appropriate response type
- **Workflow Routing**: Directs to conversation, image, or audio generation
- **Context Awareness**: Considers conversation history and user intent

### **4. Memory Management System**

#### **Memory Extraction**
- **Importance Analysis**: AI-powered filtering of important information
- **Memory Storage**: Vector-based storage in Qdrant
- **Duplicate Prevention**: Checks for similar existing memories

#### **Memory Retrieval**
- **Semantic Search**: Context-aware memory retrieval
- **Relevance Scoring**: Ranks memories by relevance to current context
- **Memory Injection**: Formats and injects memories into responses

### **5. RAG (Retrieval-Augmented Generation) System**

#### **Document Processing**
- **Automatic Detection**: Monitors for new PDF documents
- **Chunking Strategy**: Intelligent document segmentation
- **Embedding Generation**: Creates vector embeddings for semantic search

#### **Document Retrieval**
- **Two-level Search**: Product info vs technical specifications
- **Relevance Filtering**: Score-based result filtering
- **Context Integration**: Formats document context for LLM

#### **RAG Routing**
- **Query Analysis**: AI-powered decision on RAG usage
- **Level Selection**: Chooses appropriate retrieval level
- **Fallback Handling**: Graceful degradation to standard responses

### **6. AI Model Integration**

#### **Language Models**
- **Primary LLM**: Groq with Llama 3.3 for main responses
- **Small LLM**: Gemma2-9B for lighter tasks
- **Vision Model**: Llama 3.2 Vision for image understanding

#### **Speech Processing**
- **Text-to-Speech**: ElevenLabs for natural voice synthesis
- **Speech-to-Text**: Whisper for audio transcription
- **Voice Configuration**: Customizable voice settings

#### **Image Processing**
- **Image Generation**: Together AI FLUX models
- **Image Analysis**: Vision models for understanding
- **Prompt Enhancement**: AI-generated image prompts

### **7. Data Storage Layer**

#### **Vector Database (Qdrant)**
- **Memory Storage**: Long-term conversation memories
- **Document Storage**: PDF chunks and embeddings
- **Semantic Search**: Vector similarity search

#### **SQLite State Storage**
- **Conversation State**: Short-term conversation history
- **Session Management**: User session persistence
- **Checkpointing**: LangGraph state checkpointing

## Key Interaction Patterns

### **1. Message Processing Flow**
1. **Input Reception**: User sends message via WhatsApp or Chainlit
2. **Media Processing**: Audio/images are processed and analyzed
3. **Memory Extraction**: Important information is extracted and stored
4. **Routing Decision**: AI determines appropriate response type
5. **Context Enrichment**: Memories and documents are retrieved
6. **Response Generation**: Appropriate AI models generate responses
7. **State Persistence**: Conversation state is saved
8. **Response Delivery**: Multi-modal response is sent to user

### **2. RAG Integration Flow**
1. **Query Analysis**: User query is analyzed for document needs
2. **RAG Decision**: AI decides whether to use document retrieval
3. **Level Selection**: Chooses between first-level or second-level retrieval
4. **Document Search**: Searches vector database for relevant documents
5. **Context Integration**: Document context is formatted and injected
6. **Enhanced Response**: LLM generates response with document citations

### **3. Memory Management Flow**
1. **Memory Extraction**: Each message is analyzed for importance
2. **Importance Filtering**: AI determines if information should be stored
3. **Vector Storage**: Important memories are stored in Qdrant
4. **Memory Retrieval**: Relevant memories are retrieved based on context
5. **Context Injection**: Memories are formatted and injected into responses

### **4. State Persistence Flow**
1. **State Updates**: Conversation state is updated with each interaction
2. **Checkpointing**: State is saved to SQLite for persistence
3. **Session Management**: User sessions are maintained across interactions
4. **State Loading**: Previous state is loaded for conversation continuity

## Error Handling and Fallbacks

### **1. Graceful Degradation**
- **RAG Failures**: Fallback to standard conversation responses
- **Memory Failures**: Continue without memory context
- **Model Failures**: Error messages with retry options
- **Media Failures**: Fallback to text-only responses

### **2. Error Recovery**
- **Network Issues**: Retry mechanisms for API calls
- **Timeout Handling**: Configurable timeouts for all operations
- **Resource Limits**: Memory and processing limits
- **Validation**: Input validation and sanitization

### **3. Monitoring and Logging**
- **LangSmith Integration**: Comprehensive tracing and debugging
- **Error Logging**: Detailed error logging for debugging
- **Performance Monitoring**: Response time and resource usage tracking
- **User Feedback**: Error messages and recovery suggestions

This component interaction diagram shows the sophisticated orchestration of multiple AI services, memory systems, and user interfaces that make MetafyPlumb a comprehensive and production-ready AI plumbing assistant. 