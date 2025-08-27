from typing import List, TypedDict, Optional, Dict, Any
from langchain.schema import BaseMessage, HumanMessage, Document
from langgraph.graph import MessagesState


class AICompanionState(MessagesState):
    # From AgentState
    documents: List[Document]
    on_topic: str
    rephrased_question: str
    proceed_to_generate: bool
    rephrase_count: int
    question: HumanMessage

    # From AICompanionState
    summary: str
    workflow: str  # "conversation", "image", or "audio"
    audio_buffer: Optional[bytes]
    image_path: Optional[str]
    current_activity: str
    apply_activity: bool
    memory_context: str
    
    # RAG-related fields
    use_rag: bool
    document_context: str
    document_citations: List[str]
    retrieved_documents: List[Dict[str, Any]]
    document_retrieval_success: bool
    used_documents: bool
    documents_processed: int
    chunks_created: int
    
    # Second-level RAG product confirmation fields
    pending_product_confirmation: bool
    identified_product: Optional[Dict[str, Any]]
    confirmation_message: str
    product_search_context: str
    rag_level: str
    collection_used: str
    document_search_score: float
    fallback_reason: Optional[str]
    
    # Second-level RAG specific fields
    second_level_product_id: Optional[str]
    second_level_product_name: Optional[str]
    second_level_product_key: Optional[str]
    second_level_extraction_confidence: Optional[str]
    second_level_collection_used: Optional[str]
    second_level_document_context: str
    second_level_document_citations: List[str]
    second_level_retrieved_documents: List[Dict[str, Any]]
    second_level_document_search_score: float
    second_level_fallback_reason: Optional[str]
