# Enhanced LangGraph Flow Diagram - AI Companion System

## Complete Workflow Overview

```mermaid
graph TD
    %% Start and Initial Processing
    START([📥 START]) --> MEMORY_EXTRACT[🧠 Memory Extraction Node]
    MEMORY_EXTRACT --> DOC_PROCESS[📄 Document Processing Node]
    DOC_PROCESS --> ROUTER[🎯 Router Node]
    ROUTER --> CONTEXT_INJECT[🔄 Context Injection Node]
    CONTEXT_INJECT --> MEMORY_INJECT[💭 Memory Injection Node]
    MEMORY_INJECT --> RAG_DECISION[🤔 RAG Routing Decision Node]
    
    %% RAG Decision Flow
    RAG_DECISION -->|Use RAG| RAG_LEVEL[RAG Level Decider Node]
    RAG_DECISION -->|No RAG| WORKFLOW_DECISION{Workflow Type}
    
    %% RAG Level Decision
    RAG_LEVEL -->|First Level| FIRST_RETRIEVER[First Level Retriever Node]
    RAG_LEVEL -->|Second Level| SECOND_RETRIEVER[Second Level Retriever Node]
    
    %% RAG Retrieval Results
    FIRST_RETRIEVER --> RAG_RESPONSE_DECISION{Document Retrieval Success?}
    SECOND_RETRIEVER --> RAG_RESPONSE_DECISION
    
    RAG_RESPONSE_DECISION -->|Yes| RAG_ENHANCED_RESPONSE[RAG Enhanced Response Node]
    RAG_RESPONSE_DECISION -->|No| WORKFLOW_DECISION
    
    %% Workflow Type Decision
    WORKFLOW_DECISION -->|Conversation| CONVERSATION[Conversation Node]
    WORKFLOW_DECISION -->|Image| IMAGE_NODE[Image Generation Node]
    WORKFLOW_DECISION -->|Audio| AUDIO_NODE[Audio Generation Node]
    
    %% Response Nodes to Summarization
    CONVERSATION --> SUMMARIZE_CHECK{Should Summarize?}
    IMAGE_NODE --> SUMMARIZE_CHECK
    AUDIO_NODE --> SUMMARIZE_CHECK
    RAG_ENHANCED_RESPONSE --> SUMMARIZE_CHECK
    
    %% Summarization Decision
    SUMMARIZE_CHECK -->|Yes| SUMMARIZE[Summarize Conversation Node]
    SUMMARIZE_CHECK -->|No| END([📤 END])
    SUMMARIZE --> END
    
    %% Styling
    classDef startEnd fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    classDef processNode fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef decisionNode fill:#fff3e0,stroke:#e65100,stroke-width:2px
    classDef responseNode fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
    classDef ragNode fill:#fce4ec,stroke:#880e4f,stroke-width:2px
    classDef memoryNode fill:#e0f2f1,stroke:#004d40,stroke-width:2px
    
    class START,END startEnd
    class MEMORY_EXTRACT,DOC_PROCESS,ROUTER,CONTEXT_INJECT,SUMMARIZE processNode
    class RAG_DECISION,RAG_LEVEL,WORKFLOW_DECISION,RAG_RESPONSE_DECISION,SUMMARIZE_CHECK decisionNode
    class CONVERSATION,IMAGE_NODE,AUDIO_NODE responseNode
    class FIRST_RETRIEVER,SECOND_RETRIEVER,RAG_ENHANCED_RESPONSE ragNode
    class MEMORY_INJECT memoryNode
```

## Detailed Node Descriptions

### Core Processing Nodes
- **🧠 Memory Extraction Node**: Extracts important information from user messages and stores in Qdrant vector database
- **📄 Document Processing Node**: Automatically processes new PDF documents from `documents/pdfs/` folder
- **🎯 Router Node**: Analyzes user message to determine workflow type (conversation, image, or audio)
- **🔄 Context Injection Node**: Adds current activity context from schedule system
- **💭 Memory Injection Node**: Retrieves relevant long-term memories and formats them for context

### RAG System Nodes
- **🤔 RAG Routing Decision Node**: Uses LLM to decide whether query needs document retrieval
- **RAG Level Decider Node**: Determines if query needs first-level (product info) or second-level (technical specs)
- **First Level Retriever Node**: Searches for product information, recommendations, and overview documents
- **Second Level Retriever Node**: Searches for technical specifications, installation guides, and detailed docs
- **RAG Enhanced Response Node**: Generates responses with document context and citations

### Response Generation Nodes
- **💬 Conversation Node**: Standard text responses using character chain with memory context
- **🖼️ Image Generation Node**: Creates images using Together AI FLUX models with scenario generation
- **🎵 Audio Generation Node**: Converts responses to speech using ElevenLabs TTS

### Utility Nodes
- **📋 Summarize Conversation Node**: Creates conversation summaries and cleans up message history

## RAG Decision Logic

```mermaid
graph TD
    USER_QUERY[❓ User Query] --> LLM_ANALYSIS[🤖 LLM Analysis]
    
    LLM_ANALYSIS --> RAG_NEEDED{Needs RAG?}
    RAG_NEEDED -->|Yes| LEVEL_ANALYSIS[🔍 Level Analysis]
    RAG_NEEDED -->|No| REGULAR_FLOW[💬 Regular Conversation]
    
    LEVEL_ANALYSIS --> FIRST_LEVEL{First Level?}
    FIRST_LEVEL -->|Yes| PRODUCT_SEARCH[📦 Product Search]
    FIRST_LEVEL -->|No| TECH_SEARCH[🔧 Technical Search]
    
    PRODUCT_SEARCH --> PRODUCT_RESULTS{Results Found?}
    TECH_SEARCH --> TECH_RESULTS{Results Found?}
    
    PRODUCT_RESULTS -->|Yes| ENHANCE_WITH_PRODUCTS[🎯 Enhance with Product Info]
    PRODUCT_RESULTS -->|No| REGULAR_FLOW
    TECH_RESULTS -->|Yes| ENHANCE_WITH_TECH[🎯 Enhance with Tech Specs]
    TECH_RESULTS -->|No| REGULAR_FLOW
    
    ENHANCE_WITH_PRODUCTS --> FINAL_RESPONSE[✅ Final Response]
    ENHANCE_WITH_TECH --> FINAL_RESPONSE
    REGULAR_FLOW --> FINAL_RESPONSE
    
    %% Decision Criteria
    subgraph "RAG Triggers"
        PRODUCT_KEYWORDS["Product, price, recommendation, feature"]
        TECH_KEYWORDS["How to, install, repair, specification, guide"]
    end
    
    LLM_ANALYSIS -.-> PRODUCT_KEYWORDS
    LLM_ANALYSIS -.-> TECH_KEYWORDS
```

## Memory Management Flow

```mermaid
graph TD
    NEW_MESSAGE[📨 New Message] --> IMPORTANCE_CHECK{Important Info?}
    
    IMPORTANCE_CHECK -->|Yes| FORMAT_MEMORY[📝 Format Memory]
    IMPORTANCE_CHECK -->|No| SKIP_STORAGE[⏭️ Skip Storage]
    
    FORMAT_MEMORY --> SIMILAR_CHECK{Similar Memory Exists?}
    SIMILAR_CHECK -->|No| STORE_VECTOR[💾 Store in Qdrant]
    SIMILAR_CHECK -->|Yes| SKIP_STORAGE
    
    %% Memory Retrieval
    CONVERSATION_CONTEXT[💭 Conversation Context] --> SEMANTIC_SEARCH[🔍 Semantic Search]
    SEMANTIC_SEARCH --> RELEVANT_MEMORIES[📚 Relevant Memories]
    RELEVANT_MEMORIES --> FORMAT_FOR_PROMPT[📝 Format for Prompt]
    FORMAT_FOR_PROMPT --> INJECT_INTO_RESPONSE[💉 Inject into Response]
    
    STORE_VECTOR -.-> SEMANTIC_SEARCH
    
    %% Memory Types
    subgraph "Memory Categories"
        USER_PREFS[👤 User Preferences]
        CONV_HISTORY[📚 Conversation History]
        TECH_DETAILS[🔧 Technical Details]
        PERSONAL_INFO[👤 Personal Information]
        DOCUMENT_QUERIES[📖 Document Queries]
    end
    
    FORMAT_MEMORY --> USER_PREFS
    FORMAT_MEMORY --> CONV_HISTORY
    FORMAT_MEMORY --> TECH_DETAILS
    FORMAT_MEMORY --> PERSONAL_INFO
    FORMAT_MEMORY --> DOCUMENT_QUERIES
```

## State Management and Data Flow

```mermaid
graph LR
    subgraph "Input State"
        MESSAGES[📨 Messages]
        USER_QUERY[❓ User Query]
        AUDIO_BUFFER[🎵 Audio Buffer]
        IMAGE_PATH[🖼️ Image Path]
    end
    
    subgraph "Processing State"
        MEMORY_CONTEXT[🧠 Memory Context]
        DOCUMENT_CONTEXT[📚 Document Context]
        CURRENT_ACTIVITY[📅 Current Activity]
        WORKFLOW[🎯 Workflow Type]
        USE_RAG[🤔 Use RAG]
        RAG_LEVEL[📊 RAG Level]
        DOC_RETRIEVAL_SUCCESS[✅ Doc Retrieval Success]
    end
    
    subgraph "Output State"
        AI_RESPONSE[💬 AI Response]
        GENERATED_IMAGE[🖼️ Generated Image]
        GENERATED_AUDIO[🎵 Generated Audio]
        SUMMARY[📋 Summary]
        DOCUMENT_CITATIONS[📖 Document Citations]
    end
    
    %% Data Flow
    USER_QUERY --> MESSAGES
    MESSAGES --> MEMORY_CONTEXT
    MESSAGES --> DOCUMENT_CONTEXT
    MESSAGES --> WORKFLOW
    
    MEMORY_CONTEXT --> AI_RESPONSE
    DOCUMENT_CONTEXT --> AI_RESPONSE
    CURRENT_ACTIVITY --> AI_RESPONSE
    WORKFLOW --> AI_RESPONSE
    WORKFLOW --> GENERATED_IMAGE
    WORKFLOW --> GENERATED_AUDIO
    
    DOC_RETRIEVAL_SUCCESS --> DOCUMENT_CITATIONS
    DOCUMENT_CITATIONS --> AI_RESPONSE
    
    MESSAGES --> SUMMARY
```

## Error Handling and Fallbacks

```mermaid
graph TD
    NODE_EXECUTION[⚙️ Node Execution] --> SUCCESS_CHECK{✅ Success?}
    
    SUCCESS_CHECK -->|Yes| CONTINUE_FLOW[➡️ Continue Flow]
    SUCCESS_CHECK -->|No| ERROR_TYPE{Error Type?}
    
    ERROR_TYPE -->|Memory Error| MEMORY_FALLBACK[🧠 Continue Without Memory]
    ERROR_TYPE -->|Document Error| DOC_FALLBACK[📚 Continue Without Documents]
    ERROR_TYPE -->|RAG Error| RAG_FALLBACK[🎯 Fallback to Regular Conversation]
    ERROR_TYPE -->|Model Error| MODEL_FALLBACK[🤖 Use Fallback Model]
    ERROR_TYPE -->|API Error| API_FALLBACK[🌐 Retry with Backoff]
    
    MEMORY_FALLBACK --> CONTINUE_FLOW
    DOC_FALLBACK --> CONTINUE_FLOW
    RAG_FALLBACK --> CONTINUE_FLOW
    MODEL_FALLBACK --> CONTINUE_FLOW
    API_FALLBACK --> CONTINUE_FLOW
    
    %% Error Categories
    subgraph "Error Types"
        VECTOR_STORE_ERROR[🗄️ Vector Store Connection]
        PDF_PROCESSING_ERROR[📄 PDF Processing]
        GROQ_API_ERROR[🤖 Groq API]
        ELEVENLABS_ERROR[🔊 ElevenLabs API]
        TOGETHER_ERROR[🎨 Together AI API]
        QDRANT_ERROR[🗄️ Qdrant Connection]
    end
    
    ERROR_TYPE --> VECTOR_STORE_ERROR
    ERROR_TYPE --> PDF_PROCESSING_ERROR
    ERROR_TYPE --> GROQ_API_ERROR
    ERROR_TYPE --> ELEVENLABS_ERROR
    ERROR_TYPE --> TOGETHER_ERROR
    ERROR_TYPE --> QDRANT_ERROR
```

## Component Integration

```mermaid
graph TB
    subgraph "User Interfaces"
        WA[📱 WhatsApp API]
        CL[🌐 Chainlit Web]
    end
    
    subgraph "API Gateway"
        WEBHOOK[🔗 FastAPI Webhook]
    end
    
    subgraph "Core Engine"
        LANGGRAPH[🧠 LangGraph Workflow]
        STATE_MANAGER[💾 State Manager]
    end
    
    subgraph "AI Services"
        GROQ[🤖 Groq LLM]
        ELEVENLABS[🔊 ElevenLabs TTS]
        TOGETHER[🎨 Together AI]
        WHISPER[🎤 Whisper STT]
    end
    
    subgraph "Data Storage"
        QDRANT[🗄️ Qdrant Vector DB]
        SQLITE[💿 SQLite State]
    end
    
    subgraph "Processing Modules"
        MEMORY_MANAGER[🧠 Memory Manager]
        DOC_MANAGER[📚 Document Manager]
        SCHEDULE_GEN[📅 Schedule Generator]
    end
    
    %% Connections
    WA --> WEBHOOK
    CL --> WEBHOOK
    WEBHOOK --> LANGGRAPH
    LANGGRAPH --> STATE_MANAGER
    
    LANGGRAPH --> GROQ
    LANGGRAPH --> ELEVENLABS
    LANGGRAPH --> TOGETHER
    LANGGRAPH --> WHISPER
    
    MEMORY_MANAGER --> QDRANT
    DOC_MANAGER --> QDRANT
    STATE_MANAGER --> SQLITE
    SCHEDULE_GEN --> LANGGRAPH
    
    %% Styling
    classDef interface fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    classDef engine fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef service fill:#fff3e0,stroke:#e65100,stroke-width:2px
    classDef storage fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
    classDef module fill:#fce4ec,stroke:#880e4f,stroke-width:2px
    
    class WA,CL,WEBHOOK interface
    class LANGGRAPH,STATE_MANAGER engine
    class GROQ,ELEVENLABS,TOGETHER,WHISPER service
    class QDRANT,SQLITE storage
    class MEMORY_MANAGER,DOC_MANAGER,SCHEDULE_GEN module
```

## Key Features Summary

### 🔄 **Intelligent Routing**
- AI-powered workflow type determination
- Dynamic RAG decision making
- Multi-level document retrieval

### 🧠 **Memory Management**
- Long-term memory with Qdrant vector store
- Importance-based memory filtering
- Context-aware memory retrieval

### 📚 **RAG System**
- Two-level document retrieval (product vs technical)
- Automatic PDF processing and chunking
- Citation generation and source attribution

### 🎨 **Multi-modal Support**
- Text, audio, and image processing
- Real-time streaming responses
- Cross-platform compatibility

### 🛡️ **Error Handling**
- Graceful degradation on failures
- Comprehensive fallback mechanisms
- Robust error recovery

### 📊 **Monitoring**
- LangSmith integration for tracing
- Performance monitoring
- Debug and development tools 