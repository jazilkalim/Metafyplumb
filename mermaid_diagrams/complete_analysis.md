# Complete Analysis

```mermaid
# LangGraph Flow Analysis - Generated Diagram

## Main Workflow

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

## Node Details

```mermaid
graph LR
    context_injection_node["Context Injection Node<br/>📝 ..."]
    memory_injection_node["Memory Injection Node<br/>📝 Retrieve and inject relevant memories into the cha..."]
    document_processing_node["Document Processing Node<br/>📝 Node that processes any new PDF documents in the d..."]
    first_level_retriever_node["First Level Retriever Node<br/>📝 Node that retrieves relevant documents from first-..."]
    reset_node["Reset Node<br/>📝 
    Reset the graph state to initial values.
    ..."]

```

## State Flow

```mermaid
graph LR
    subgraph "Input State"
        MESSAGES[📨 Messages]
        USER_QUERY[❓ User Query]
    end

    subgraph "Processing State"
        DOCUMENT_RETRIEVAL_SUCCESS[✅ Document Retrieval Success]
        RETRIEVED_DOCUMENTS[📄 Retrieved Documents]
        USE_RAG[🤔 Use Rag]
        SECOND_LEVEL_EXTRACTION_CONFIDENCE[📝 Second Level Extraction Confidence]
        SECOND_LEVEL_DOCUMENT_CONTEXT[📝 Second Level Document Context]
        USED_DOCUMENTS[📋 Used Documents]
        SECOND_LEVEL_DOCUMENT_CITATIONS[📝 Second Level Document Citations]
        DOCUMENTS_PROCESSED[📊 Documents Processed]
        PRODUCT_SEARCH_CONTEXT[📝 Product Search Context]
        FALLBACK_REASON[📝 Fallback Reason]
        IMAGE_PATH[🖼️ Image Path]
        SECOND_LEVEL_FALLBACK_REASON[📝 Second Level Fallback Reason]
        AUDIO_BUFFER[🎵 Audio Buffer]
        DOCUMENT_CITATIONS[📖 Document Citations]
        SECOND_LEVEL_RETRIEVED_DOCUMENTS[📝 Second Level Retrieved Documents]
        CONFIRMATION_MESSAGE[📝 Confirmation Message]
        RAG_LEVEL[📝 Rag Level]
        SECOND_LEVEL_PRODUCT_KEY[📝 Second Level Product Key]
        REPHRASE_COUNT[📝 Rephrase Count]
        MEMORY_CONTEXT[🧠 Memory Context]
        APPLY_ACTIVITY[📝 Apply Activity]
        PROCEED_TO_GENERATE[📝 Proceed To Generate]
        CURRENT_ACTIVITY[📅 Current Activity]
        WORKFLOW[🎯 Workflow]
        PENDING_PRODUCT_CONFIRMATION[📝 Pending Product Confirmation]
        REPHRASED_QUESTION[📝 Rephrased Question]
        DOCUMENT_CONTEXT[📚 Document Context]
        SECOND_LEVEL_DOCUMENT_SEARCH_SCORE[📝 Second Level Document Search Score]
        SECOND_LEVEL_COLLECTION_USED[📝 Second Level Collection Used]
        DOCUMENTS[📝 Documents]
        SECOND_LEVEL_PRODUCT_NAME[📝 Second Level Product Name]
        ON_TOPIC[📝 On Topic]
        CHUNKS_CREATED[🔢 Chunks Created]
        IDENTIFIED_PRODUCT[📝 Identified Product]
        COLLECTION_USED[📝 Collection Used]
        QUESTION[📝 Question]
        SECOND_LEVEL_PRODUCT_ID[📝 Second Level Product Id]
        DOCUMENT_SEARCH_SCORE[📝 Document Search Score]
    end

    subgraph "Output State"
        RESPONSE[💬 AI Response]
        IMAGE_PATH[🖼️ Image Path]
        AUDIO_BUFFER[🎵 Audio Buffer]
        SUMMARY[📋 Summary]
    end

    USER_QUERY --> MESSAGES
    MESSAGES --> RESPONSE

```

## Analysis Summary

### Nodes Found (5)
- **context_injection_node**: 
- **memory_injection_node**: Retrieve and inject relevant memories into the character card.
- **document_processing_node**: Node that processes any new PDF documents in the documents/pdfs folder
- **first_level_retriever_node**: Node that retrieves relevant documents from first-level vector DB (products_knowledge collection)
- **reset_node**: 
    Reset the graph state to initial values.
    
    This node clears all conversation history and resets the state
    to allow for a fresh conversation start.
    

### Edges Found (2)
- **should_summarize_conversation**: 
- **select_workflow**: 

### State Fields (39)
- `document_retrieval_success`
- `retrieved_documents`
- `use_rag`
- `second_level_extraction_confidence`
- `second_level_document_context`
- `used_documents`
- `second_level_document_citations`
- `summary`
- `documents_processed`
- `product_search_context`
- `fallback_reason`
- `image_path`
- `second_level_fallback_reason`
- `audio_buffer`
- `document_citations`
- `second_level_retrieved_documents`
- `confirmation_message`
- `rag_level`
- `second_level_product_key`
- `rephrase_count`
- `memory_context`
- `apply_activity`
- `proceed_to_generate`
- `current_activity`
- `workflow`
- `pending_product_confirmation`
- `rephrased_question`
- `document_context`
- `second_level_document_search_score`
- `second_level_collection_used`
- `documents`
- `second_level_product_name`
- `on_topic`
- `chunks_created`
- `identified_product`
- `collection_used`
- `question`
- `second_level_product_id`
- `document_search_score`

```
