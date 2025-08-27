# LangGraph Flow Diagram - AI Companion System

## Main Workflow Diagram

```mermaid
graph TD
    START([📥 START]) --> MEMORY_EXTRACT[🧠 Memory Extraction Node]
    MEMORY_EXTRACT --> DOC_PROCESS[📄 Document Processing Node]
    DOC_PROCESS --> ROUTER[🎯 Router Node]
    ROUTER --> CONTEXT_INJECT[🔄 Context Injection Node]
    CONTEXT_INJECT --> MEMORY_INJECT[💭 Memory Injection Node]
    MEMORY_INJECT --> RAG_ROUTING[🤔 RAG Routing Decision Node]
    
    RAG_ROUTING -->|Technical Question?| DOC_RETRIEVAL[📚 Document Retrieval Node]
    RAG_ROUTING -->|Regular Chat| CONVERSATION[💬 Conversation Node]
    RAG_ROUTING -->|Image Request| IMAGE[🖼️ Image Node]
    RAG_ROUTING -->|Audio Request| AUDIO[🎵 Audio Node]
    
    DOC_RETRIEVAL -->|Documents Found| RAG_RESPONSE[🎯 RAG Enhanced Response Node]
    DOC_RETRIEVAL -->|No Documents| CONVERSATION
    
    CONVERSATION --> SUMMARIZE_CHECK{📝 Should Summarize?}
    IMAGE --> SUMMARIZE_CHECK
    AUDIO --> SUMMARIZE_CHECK
    RAG_RESPONSE --> SUMMARIZE_CHECK
    
    SUMMARIZE_CHECK -->|Yes| SUMMARIZE[📋 Summarize Conversation Node]
    SUMMARIZE_CHECK -->|No| END([📤 END])
    
    SUMMARIZE --> END
    
    %% Styling
    classDef startEnd fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    classDef processNode fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef decisionNode fill:#fff3e0,stroke:#e65100,stroke-width:2px
    classDef responseNode fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
    
    class START,END startEnd
    class MEMORY_EXTRACT,DOC_PROCESS,ROUTER,CONTEXT_INJECT,MEMORY_INJECT,DOC_RETRIEVAL,SUMMARIZE processNode
    class RAG_ROUTING,SUMMARIZE_CHECK decisionNode
    class CONVERSATION,IMAGE,AUDIO,RAG_RESPONSE responseNode
```

## Detailed Node Descriptions

### Core Processing Nodes
- **🧠 Memory Extraction Node**: Extracts and stores important information from user messages
- **📄 Document Processing Node**: Processes new PDF documents from the documents/pdfs folder
- **🎯 Router Node**: Determines workflow type (conversation, image, or audio)
- **🔄 Context Injection Node**: Adds current activity context to the conversation
- **💭 Memory Injection Node**: Retrieves and injects relevant long-term memories

### Decision Nodes
- **🤔 RAG Routing Decision Node**: Decides whether to use RAG based on question type
- **📝 Should Summarize?**: Checks if conversation should be summarized

### Response Nodes
- **💬 Conversation Node**: Generates text responses using character chain
- **🖼️ Image Node**: Creates images using text-to-image generation
- **🎵 Audio Node**: Generates audio responses using text-to-speech
- **🎯 RAG Enhanced Response Node**: Generates responses with document context and citations

### Utility Nodes
- **📚 Document Retrieval Node**: Searches and retrieves relevant documents
- **📋 Summarize Conversation Node**: Creates conversation summaries and cleans up message history

## State Flow

```mermaid
graph LR
    subgraph "Input State"
        MESSAGES[📨 Messages]
        USER_QUERY[❓ User Query]
    end
    
    subgraph "Processing State"
        MEMORY_CONTEXT[🧠 Memory Context]
        DOC_CONTEXT[📚 Document Context]
        CURRENT_ACTIVITY[📅 Current Activity]
        WORKFLOW[🎯 Workflow Type]
    end
    
    subgraph "Output State"
        RESPONSE[💬 AI Response]
        IMAGE_PATH[🖼️ Image Path]
        AUDIO_BUFFER[🎵 Audio Buffer]
        SUMMARY[📋 Summary]
    end
    
    USER_QUERY --> MESSAGES
    MESSAGES --> MEMORY_CONTEXT
    MESSAGES --> DOC_CONTEXT
    MEMORY_CONTEXT --> RESPONSE
    DOC_CONTEXT --> RESPONSE
    CURRENT_ACTIVITY --> RESPONSE
    WORKFLOW --> RESPONSE
    WORKFLOW --> IMAGE_PATH
    WORKFLOW --> AUDIO_BUFFER
    MESSAGES --> SUMMARY
```

## RAG Workflow Detail

```mermaid
graph TD
    USER_QUERY[❓ User Query] --> TECHNICAL_CHECK{🔍 Technical Question?}
    
    TECHNICAL_CHECK -->|Yes| DOC_SEARCH[📚 Search Documents]
    TECHNICAL_CHECK -->|No| REGULAR_CHAT[💬 Regular Conversation]
    
    DOC_SEARCH --> DOCS_FOUND{📖 Documents Found?}
    DOCS_FOUND -->|Yes| ENHANCE_RESPONSE[🎯 Enhance with Documents]
    DOCS_FOUND -->|No| REGULAR_CHAT
    
    ENHANCE_RESPONSE --> ADD_CITATIONS[📖 Add Citations]
    ADD_CITATIONS --> FINAL_RESPONSE[✅ Final Response]
    REGULAR_CHAT --> FINAL_RESPONSE
    
    %% Technical keywords that trigger RAG
    subgraph "Technical Keywords"
        HOW_TO["how to"]
        WHAT_IS["what is"]
        EXPLAIN["explain"]
        GUIDE["guide"]
        STEPS["steps"]
        PROCEDURE["procedure"]
        INSTALL["install"]
        REPAIR["repair"]
        FIX["fix"]
    end
    
    TECHNICAL_CHECK -.-> HOW_TO
    TECHNICAL_CHECK -.-> WHAT_IS
    TECHNICAL_CHECK -.-> EXPLAIN
    TECHNICAL_CHECK -.-> GUIDE
    TECHNICAL_CHECK -.-> STEPS
    TECHNICAL_CHECK -.-> PROCEDURE
    TECHNICAL_CHECK -.-> INSTALL
    TECHNICAL_CHECK -.-> REPAIR
    TECHNICAL_CHECK -.-> FIX
```

## Memory Management Flow

```mermaid
graph TD
    NEW_MESSAGE[📨 New Message] --> EXTRACT_MEMORIES[🧠 Extract Memories]
    EXTRACT_MEMORIES --> STORE_MEMORIES[💾 Store in Vector DB]
    
    CONVERSATION_CONTEXT[💭 Conversation Context] --> RETRIEVE_MEMORIES[🔍 Retrieve Relevant Memories]
    RETRIEVE_MEMORIES --> FORMAT_MEMORIES[📝 Format for Prompt]
    FORMAT_MEMORIES --> INJECT_MEMORIES[💉 Inject into Response]
    
    STORE_MEMORIES -.-> RETRIEVE_MEMORIES
    
    subgraph "Memory Types"
        USER_PREFERENCES[👤 User Preferences]
        CONVERSATION_HISTORY[📚 Conversation History]
        TECHNICAL_DETAILS[🔧 Technical Details]
        PERSONAL_INFO[👤 Personal Information]
    end
    
    EXTRACT_MEMORIES --> USER_PREFERENCES
    EXTRACT_MEMORIES --> CONVERSATION_HISTORY
    EXTRACT_MEMORIES --> TECHNICAL_DETAILS
    EXTRACT_MEMORIES --> PERSONAL_INFO
```

## Error Handling and Fallbacks

```mermaid
graph TD
    NODE_EXECUTION[⚙️ Node Execution] --> SUCCESS{✅ Success?}
    
    SUCCESS -->|Yes| CONTINUE[➡️ Continue Flow]
    SUCCESS -->|No| ERROR_HANDLING[🛠️ Error Handling]
    
    ERROR_HANDLING --> MEMORY_ERROR{🧠 Memory Error?}
    ERROR_HANDLING --> DOC_ERROR{📚 Document Error?}
    ERROR_HANDLING --> RAG_ERROR{🎯 RAG Error?}
    
    MEMORY_ERROR -->|Yes| CONTINUE_WITHOUT_MEMORY[➡️ Continue Without Memory]
    DOC_ERROR -->|Yes| CONTINUE_WITHOUT_DOCS[➡️ Continue Without Documents]
    RAG_ERROR -->|Yes| FALLBACK_CONVERSATION[💬 Fallback to Regular Conversation]
    
    CONTINUE_WITHOUT_MEMORY --> CONTINUE
    CONTINUE_WITHOUT_DOCS --> CONTINUE
    FALLBACK_CONVERSATION --> CONTINUE
    
    subgraph "Error Types"
        VECTOR_STORE_ERROR[🗄️ Vector Store Error]
        PDF_PROCESSING_ERROR[📄 PDF Processing Error]
        API_ERROR[🌐 API Error]
        TIMEOUT_ERROR[⏰ Timeout Error]
    end
    
    ERROR_HANDLING --> VECTOR_STORE_ERROR
    ERROR_HANDLING --> PDF_PROCESSING_ERROR
    ERROR_HANDLING --> API_ERROR
    ERROR_HANDLING --> TIMEOUT_ERROR
``` 