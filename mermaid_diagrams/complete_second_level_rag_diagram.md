# Complete Second-Level RAG Workflow: Phase 1 + Phase 2

## Complete Workflow Diagram

```mermaid
flowchart TD
    A[User Query] --> B{Check pending_confirmation?}
    
    B -->|Yes| C[Handle Product Confirmation]
    B -->|No| D[Reset Confirmation State]
    
    D --> E[Extract Context from Last 5 Messages]
    E --> F[Search product_knowledge Collection]
    
    F --> G{Products Found?}
    G -->|No| H[Return: no_products_found]
    G -->|Yes| I[Identify Top Product Match]
    
    I --> J[Generate Confirmation Message]
    J --> K[Set pending_confirmation = True]
    K --> L[Store Product Info in State]
    L --> M[Return: waiting_for_confirmation]
    
    C --> N{User Confirms?}
    N -->|Yes| O[Phase 2: Retrieve Detailed Documents]
    N -->|No| P[Return: user_denied_confirmation]
    
    O --> Q[Construct Collection Name]
    Q --> R[Search product_<id>_detailed_docs]
    
    R --> S{Detailed Docs Found?}
    S -->|Yes| T[Process Search Results]
    S -->|No| U[Return: no_documents_found]
    
    T --> V[Format Document Context]
    V --> W[Generate Citations]
    W --> X[Return: detailed_docs_success]
    
    H --> Y[Fallback to RAG Enhanced Node]
    M --> Z[User Responds to Confirmation]
    Z --> B
    P --> Y
    U --> Y
    X --> Y
```

## Detailed Phase 2 Flow

```mermaid
flowchart TD
    A[User Confirms Product] --> B[Get Original Query Context]
    B --> C[Construct Collection Name]
    C --> D[product_<product_id>_detailed_docs]
    
    D --> E[Generate Query Embedding]
    E --> F[Search Qdrant Collection]
    
    F --> G{Search Results?}
    G -->|No| H[Return: no_documents_found]
    G -->|Yes| I[Filter by Score Threshold]
    
    I --> J{Filtered Results?}
    J -->|No| K[Return: below_threshold]
    J -->|Yes| L[Process Documents]
    
    L --> M[Extract Text & Metadata]
    M --> N[Build Document Context]
    N --> O[Generate Citations]
    O --> P[Return Success Result]
    
    H --> Q[Fallback to RAG Enhanced]
    K --> Q
    P --> Q
```

## State Management Flow

```mermaid
stateDiagram-v2
    [*] --> NewQuery: User asks about product
    
    NewQuery --> ProductSearch: Reset confirmation state
    ProductSearch --> ProductFound: Products identified
    ProductSearch --> NoProducts: No products found
    
    ProductFound --> WaitingConfirmation: Generate confirmation
    WaitingConfirmation --> UserConfirms: User says "yes"
    WaitingConfirmation --> UserDenies: User says "no"
    
    UserConfirms --> DetailedSearch: Search product-specific collection
    DetailedSearch --> DocsFound: Detailed documents found
    DetailedSearch --> NoDocs: No detailed documents
    
    DocsFound --> Success: Return detailed context
    NoDocs --> Fallback: Fallback to RAG Enhanced
    
    UserDenies --> Fallback: Fallback to RAG Enhanced
    NoProducts --> Fallback: Fallback to RAG Enhanced
    
    Success --> [*]: Reset state for next query
    Fallback --> [*]: Reset state for next query
```

## Collection Naming Convention

```mermaid
graph LR
    A[Product ID: 0fe96f49-91b5-42f2-a97c-de0b1254d252] --> B[Replace dashes with underscores]
    B --> C[0fe96f49_91b5_42f2_a97c_de0b1254d252]
    C --> D[Add prefix and suffix]
    D --> E[product_0fe96f49_91b5_42f2_a97c_de0b1254d252_detailed_docs]
```

## Key Functions Implemented

### Phase 1 Functions
1. **`extract_product_context_from_messages()`** - Sliding window context extraction
2. **`identify_product_and_generate_confirmation()`** - Product identification & confirmation generation
3. **`handle_product_confirmation()`** - User confirmation processing

### Phase 2 Functions
1. **`construct_detailed_docs_collection_name()`** - Collection name construction
2. **`retrieve_detailed_documents()`** - Detailed document retrieval from product-specific collections
3. **Enhanced `handle_product_confirmation()`** - Now includes Phase 2 logic

## Data Flow

```mermaid
sequenceDiagram
    participant U as User
    participant S as Second Level Node
    participant PM as Product Manager
    participant VS as Vector Store
    participant R as RAG Enhanced Node
    
    U->>S: Query about specific product
    S->>PM: Search product_knowledge
    PM-->>S: Product found
    S-->>U: Confirm product?
    U->>S: "Yes"
    S->>VS: Search product_<id>_detailed_docs
    VS-->>S: Detailed documents
    S->>R: Pass context & citations
    R-->>U: Enhanced response
```

## Error Handling Matrix

| Scenario | Phase | Action | Fallback Reason |
|----------|-------|--------|-----------------|
| No products found | 1 | Return failure | `no_products_found` |
| Product identification failed | 1 | Return failure | `product_identification_failed` |
| User denies confirmation | 1 | Return failure | `user_denied_confirmation` |
| No detailed docs collection | 2 | Return failure | `no_documents_found` |
| Below score threshold | 2 | Return failure | `below_threshold` |
| Vector store error | Both | Return failure | `error_during_identification` |

## State Fields Used

```python
# Phase 1 Fields
pending_product_confirmation: bool
identified_product: Optional[Dict[str, Any]]
confirmation_message: str
product_search_context: str

# Phase 2 Fields (inherited from Phase 1)
document_retrieval_success: bool
document_context: str
retrieved_documents: List[Dict[str, Any]]
document_citations: List[str]
collection_used: str
document_search_score: float
fallback_reason: Optional[str]
detailed_docs_found: bool  # New field for Phase 2
```

## Performance Considerations

- **Sliding Window**: Last 5 messages for context (configurable)
- **Score Threshold**: 0.3 minimum for detailed docs (configurable)
- **Result Limit**: 5 documents per search (configurable)
- **Context Truncation**: 500 characters per document (configurable)

## Next Steps

The complete second-level RAG workflow is now implemented and ready for:
1. **Integration Testing**: Test with real Qdrant data
2. **Performance Optimization**: Fine-tune thresholds and limits
3. **User Experience**: Add more confirmation keywords or auto-confirmation for high confidence
4. **Monitoring**: Add metrics for success rates and fallback reasons 