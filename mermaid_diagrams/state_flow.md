# State Flow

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
