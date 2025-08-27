# Main Workflow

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
