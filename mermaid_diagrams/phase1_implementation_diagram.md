# Phase 1 Implementation: Product Identification & Confirmation

## Flow Diagram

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
    N -->|Yes| O[Set document_retrieval_success = True]
    N -->|No| P[Set document_retrieval_success = False]
    
    O --> Q[Clear Confirmation State]
    P --> Q
    Q --> R[Return: confirmation_result]
    
    H --> S[Fallback to RAG Enhanced Node]
    M --> T[User Responds to Confirmation]
    T --> B
    R --> S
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
    
    UserConfirms --> ConfirmationComplete: Proceed to Phase 2
    UserDenies --> ConfirmationComplete: Fallback to RAG Enhanced
    
    NoProducts --> ConfirmationComplete: Fallback to RAG Enhanced
    ConfirmationComplete --> [*]: Reset state for next query
```

## Key Functions

### 1. `extract_product_context_from_messages(messages, max_messages=5)`
- Uses sliding window approach
- Combines last 5 messages for context
- Returns concatenated text for product search

### 2. `identify_product_and_generate_confirmation(search_result, user_message)`
- Extracts top product match from search results
- Generates user-friendly confirmation message
- Returns product info and confirmation text

### 3. `handle_product_confirmation(state)`
- Processes user's confirmation response
- Supports multiple confirmation keywords
- Clears state after processing

### 4. `second_level_retriever_node(state)`
- Main orchestrator function
- Handles both new queries and confirmations
- Manages state transitions

## State Fields Added

```python
# New fields in AICompanionState
pending_product_confirmation: bool
identified_product: Optional[Dict[str, Any]]
confirmation_message: str
product_search_context: str
fallback_reason: Optional[str]
```

## Error Handling

- **Missing Qdrant**: Graceful fallback with `no_products_found`
- **Product Identification Failed**: Fallback with `product_identification_failed`
- **User Denial**: Fallback with `user_denied_confirmation`
- **General Errors**: Fallback with `error_during_identification`

## Next Steps: Phase 2

Phase 2 will implement the actual detailed document retrieval from product-specific collections:
- Construct collection name: `product_<product_id>_detailed_docs`
- Search for technical documents, installation guides, etc.
- Format results for RAG enhanced response 