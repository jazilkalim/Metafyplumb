# Enhanced RAG Workflow Diagram - Complete LangGraph Flow

## Complete Enhanced Workflow with RAG Integration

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
    RAG_DECISION -->|Use RAG + Conversation| RAG_LEVEL[RAG Level Decider Node]
    RAG_DECISION -->|Regular Conversation| CONVERSATION[💬 Conversation Node]
    RAG_DECISION -->|Image Request| IMAGE[🖼️ Image Node]
    RAG_DECISION -->|Audio Request| AUDIO[🎵 Audio Node]
    
    %% RAG Level Decision
    RAG_LEVEL -->|First Level| FIRST_RETRIEVER[📚 First Level Retriever Node]
    RAG_LEVEL -->|Second Level| SECOND_RETRIEVER[📖 Second Level Retriever Node]
    RAG_LEVEL -->|Fallback| CONVERSATION
    
    %% RAG Retrieval and Response
    FIRST_RETRIEVER -->|Documents Found| RAG_RESPONSE[🎯 RAG Enhanced Response Node]
    FIRST_RETRIEVER -->|No Documents| CONVERSATION
    
    SECOND_RETRIEVER -->|Documents Found| RAG_RESPONSE
    SECOND_RETRIEVER -->|No Documents| CONVERSATION
    
    %% All Response Nodes Lead to Summarization
    CONVERSATION --> SUMMARIZE_CHECK{📝 Should Summarize?}
    IMAGE --> SUMMARIZE_CHECK
    AUDIO --> SUMMARIZE_CHECK
    RAG_RESPONSE --> SUMMARIZE_CHECK
    
    %% End Workflow
    SUMMARIZE_CHECK -->|Yes| SUMMARIZE[📋 Summarize Conversation Node]
    SUMMARIZE_CHECK -->|No| END([📤 END])
    SUMMARIZE --> END
    
    %% Styling
    classDef startEnd fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    classDef processNode fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef decisionNode fill:#fff3e0,stroke:#e65100,stroke-width:2px
    classDef responseNode fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
    classDef ragNode fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    classDef memoryNode fill:#fce4ec,stroke:#c2185b,stroke-width:2px
    
    class START,END startEnd
    class MEMORY_EXTRACT,DOC_PROCESS,ROUTER,CONTEXT_INJECT,SUMMARIZE processNode
    class RAG_DECISION,RAG_LEVEL,SUMMARIZE_CHECK decisionNode
    class CONVERSATION,IMAGE,AUDIO responseNode
    class FIRST_RETRIEVER,SECOND_RETRIEVER,RAG_RESPONSE ragNode
    class MEMORY_INJECT memoryNode
```

## RAG Decision Logic Flow

```mermaid
graph LR
    subgraph "RAG Routing Decision"
        QUERY[User Query] --> LLM_ROUTER[LLM Router]
        LLM_ROUTER -->|"Technical Question?"| USE_RAG[Use RAG]
        LLM_ROUTER -->|"Regular Chat"| NO_RAG[No RAG]
    end
    
    subgraph "RAG Level Decision"
        USE_RAG --> LEVEL_DECIDER[Level Decider]
        LEVEL_DECIDER -->|"Product Overview"| FIRST_LEVEL[First Level RAG]
        LEVEL_DECIDER -->|"Technical Specs"| SECOND_LEVEL[Second Level RAG]
    end
    
    subgraph "Document Retrieval"
        FIRST_LEVEL --> FIRST_RETRIEVE[First Level Retrieval]
        SECOND_LEVEL --> SECOND_RETRIEVE[Second Level Retrieval]
        FIRST_RETRIEVE -->|Success| RAG_ENHANCED[RAG Enhanced Response]
        FIRST_RETRIEVE -->|No Results| FALLBACK[Fallback to Conversation]
        SECOND_RETRIEVE -->|Success| RAG_ENHANCED
        SECOND_RETRIEVE -->|No Results| FALLBACK
    end
    
    NO_RAG --> REGULAR_CONV[Regular Conversation]
    RAG_ENHANCED --> FINAL_RESPONSE[Final Response]
    FALLBACK --> FINAL_RESPONSE
    REGULAR_CONV --> FINAL_RESPONSE
```

## State Flow Diagram

```mermaid
graph TD
    subgraph "Input State"
        MESSAGES[📨 Messages]
        USER_QUERY[❓ User Query]
        WORKFLOW[🎯 Workflow Type]
    end
    
    subgraph "Processing State"
        MEMORY_CONTEXT[🧠 Memory Context]
        DOCUMENT_CONTEXT[📚 Document Context]
        RAG_LEVEL[📊 RAG Level]
        USE_RAG[🤔 Use RAG Flag]
        DOCUMENT_CITATIONS[📖 Document Citations]
        RETRIEVAL_SUCCESS[✅ Retrieval Success]
    end
    
    subgraph "Output State"
        AI_RESPONSE[💬 AI Response]
        IMAGE_PATH[🖼️ Image Path]
        AUDIO_BUFFER[🎵 Audio Buffer]
        SUMMARY[📋 Summary]
        USED_DOCUMENTS[📋 Used Documents]
    end
    
    USER_QUERY --> MESSAGES
    MESSAGES --> WORKFLOW
    WORKFLOW --> USE_RAG
    USE_RAG --> RAG_LEVEL
    RAG_LEVEL --> DOCUMENT_CONTEXT
    DOCUMENT_CONTEXT --> DOCUMENT_CITATIONS
    DOCUMENT_CITATIONS --> RETRIEVAL_SUCCESS
    RETRIEVAL_SUCCESS --> AI_RESPONSE
    AI_RESPONSE --> SUMMARY
```

## Node Details

```mermaid
graph LR
    subgraph "Core Processing Nodes"
        MEMORY_EXTRACT["🧠 Memory Extraction<br/>Extracts relevant memories"]
        DOC_PROCESS["📄 Document Processing<br/>Processes new PDFs"]
        ROUTER["🎯 Router<br/>Determines workflow type"]
        CONTEXT_INJECT["🔄 Context Injection<br/>Adds activity context"]
        MEMORY_INJECT["💭 Memory Injection<br/>Adds memory context"]
    end
    
    subgraph "RAG Decision Nodes"
        RAG_DECISION["🤔 RAG Routing Decision<br/>Decides if RAG is needed"]
        RAG_LEVEL["📊 RAG Level Decider<br/>Chooses RAG level"]
    end
    
    subgraph "RAG Processing Nodes"
        FIRST_RETRIEVER["📚 First Level Retriever<br/>Product overview retrieval"]
        SECOND_RETRIEVER["📖 Second Level Retriever<br/>Technical specs retrieval"]
        RAG_RESPONSE["🎯 RAG Enhanced Response<br/>Generates RAG-enhanced answer"]
    end
    
    subgraph "Response Nodes"
        CONVERSATION["💬 Conversation<br/>Regular chat response"]
        IMAGE["🖼️ Image<br/>Image generation"]
        AUDIO["🎵 Audio<br/>Audio processing"]
    end
    
    subgraph "Memory Nodes"
        SUMMARIZE_CHECK["📝 Summarize Check<br/>Decides if to summarize"]
        SUMMARIZE["📋 Summarize<br/>Creates conversation summary"]
    end
```

## Conditional Edge Functions

### 1. `should_use_rag(state)`
- **Input**: Current state with `use_rag` and `workflow` flags
- **Logic**: 
  - If `use_rag=True` and `workflow="conversation"` → `"rag_level_decider_node"`
  - If `workflow="image"` → `"image_node"`
  - If `workflow="audio"` → `"audio_node"`
  - Otherwise → `"conversation_node"`

### 2. `decide_rag_level(state)`
- **Input**: Current state with `rag_level` field
- **Logic**:
  - If `rag_level="first_level"` → `"first_level_retriever_node"`
  - If `rag_level="second_level"` → `"second_level_retriever_node"`
  - Otherwise → `"conversation_node"` (fallback)

### 3. `should_use_rag_response(state)`
- **Input**: Current state with `document_retrieval_success` flag
- **Logic**:
  - If `document_retrieval_success=True` → `"rag_enhanced_response_node"`
  - Otherwise → `"conversation_node"`

## Workflow Summary

This enhanced workflow provides:

1. **Intelligent RAG Routing**: Automatically decides when to use RAG based on query analysis
2. **Two-Level RAG System**: 
   - First Level: Product overview, recommendations, features
   - Second Level: Technical specifications, installation guides
3. **Graceful Fallbacks**: Falls back to regular conversation if RAG fails
4. **Multi-Modal Support**: Handles text, image, and audio workflows
5. **Memory Integration**: Maintains conversation context and long-term memory
6. **Document Processing**: Automatically processes new PDF documents
7. **Comprehensive Logging**: Full LangSmith tracing and monitoring

The system is now fully functional with all conditional edges properly implemented and tested! 