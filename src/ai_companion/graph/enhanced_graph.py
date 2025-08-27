"""
Enhanced LangGraph workflow with RAG (Retrieval-Augmented Generation) integration
"""
from functools import lru_cache

# Fix Python paths to prevent old project conflicts
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent / "src"))

from ai_companion.core.path_fix import fix_python_paths
fix_python_paths()

from langgraph.graph import END, START, StateGraph

from ai_companion.graph.state import AICompanionState
from ai_companion.graph.edges import should_summarize_conversation
from ai_companion.graph.nodes import (
    audio_node,
    context_injection_node,
    conversation_node,
    image_node,
    memory_extraction_node,
    memory_injection_node,
    router_node,
    summarize_conversation_node,
    document_processing_node,
    first_level_retriever_node,
    second_level_retriever_node,
    rag_enhanced_response_node,
    rag_routing_decision_node,
    rag_level_decider_node,
)


def should_use_rag(state: AICompanionState) -> str:
    """
    Conditional edge function that decides whether to use RAG or regular conversation
    
    Args:
        state: Current workflow state
        
    Returns:
        Next node name based on RAG decision
    """
    use_rag = state.get("use_rag", False)
    workflow = state.get("workflow", "conversation")
    
    print(f"🔀 [SHOULD_USE_RAG] use_rag: {use_rag}, workflow: {workflow}")
    
    # If RAG is needed and it's a conversation workflow, route to RAG level decider
    if use_rag and workflow == "conversation":
        print(f"🔀 [SHOULD_USE_RAG] Routing to rag_level_decider_node")
        return "rag_level_decider_node"
    # Otherwise, route based on workflow type
    elif workflow == "image":
        print(f"🔀 [SHOULD_USE_RAG] Routing to image_node")
        return "image_node"
    elif workflow == "audio":
        print(f"🔀 [SHOULD_USE_RAG] Routing to audio_node")
        return "audio_node"
    else:
        print(f"🔀 [SHOULD_USE_RAG] Routing to conversation_node")
        return "conversation_node"


def decide_rag_level(state: AICompanionState) -> str:
    """
    Conditional edge function that decides which RAG level to use
    
    Args:
        state: Current workflow state
        
    Returns:
        Next node name based on RAG level decision
    """
    rag_level = state.get("rag_level", "first_level")
    
    if rag_level == "first_level":
        return "first_level_retriever_node"
    elif rag_level == "second_level":
        return "second_level_retriever_node"
    else:
        return "conversation_node"  # Fallback if undecidable


def should_use_rag_response(state: AICompanionState) -> str:
    """
    Conditional edge function that decides whether to use RAG-enhanced response
    
    Args:
        state: Current workflow state
        
    Returns:
        Next node name based on document retrieval success
    """
    rag_level = state.get("rag_level", "first_level")
    
    if rag_level == "second_level":
        # For second-level RAG, check if we have product information and context
        product_id = state.get("second_level_product_id")
        document_context = state.get("second_level_document_context", "")
        fallback_reason = state.get("second_level_fallback_reason")
        
        print(f"🔀 [SHOULD_USE_RAG_RESPONSE] Second-level RAG check:")
        print(f"   - Product ID: {product_id}")
        print(f"   - Document context length: {len(document_context)}")
        print(f"   - Fallback reason: {fallback_reason}")
        
        # If we have either a product ID with context, or a fallback reason, use RAG response
        if (product_id and document_context) or fallback_reason:
            print(f"🔀 [SHOULD_USE_RAG_RESPONSE] ✅ Routing to rag_enhanced_response_node")
            return "rag_enhanced_response_node"
        else:
            print(f"🔀 [SHOULD_USE_RAG_RESPONSE] ❌ Routing to conversation_node (no product_id with context or fallback reason)")
            return "conversation_node"
    else:
        # For first-level RAG, check the standard document retrieval success
        retrieval_success = state.get("document_retrieval_success", False)
        
        print(f"🔀 [SHOULD_USE_RAG_RESPONSE] First-level RAG check - retrieval_success: {retrieval_success}")
        
        if retrieval_success:
            print(f"🔀 [SHOULD_USE_RAG_RESPONSE] ✅ Routing to rag_enhanced_response_node")
            return "rag_enhanced_response_node"
        else:
            print(f"🔀 [SHOULD_USE_RAG_RESPONSE] ❌ Routing to conversation_node")
            return "conversation_node"


def create_enhanced_workflow_graph():
    """
    Create the enhanced LangGraph workflow with RAG integration
    
    Returns:
        StateGraph builder with RAG-enabled workflow
    """
    graph_builder = StateGraph(AICompanionState)

    # Add all existing nodes
    graph_builder.add_node("memory_extraction_node", memory_extraction_node)
    graph_builder.add_node("router_node", router_node)
    graph_builder.add_node("context_injection_node", context_injection_node)
    graph_builder.add_node("memory_injection_node", memory_injection_node)
    graph_builder.add_node("conversation_node", conversation_node)
    graph_builder.add_node("image_node", image_node)
    graph_builder.add_node("audio_node", audio_node)
    graph_builder.add_node("summarize_conversation_node", summarize_conversation_node)
    
    # Add new RAG nodes
    graph_builder.add_node("rag_routing_decision_node", rag_routing_decision_node)
    graph_builder.add_node("rag_level_decider_node", rag_level_decider_node)
    graph_builder.add_node("first_level_retriever_node", first_level_retriever_node)
    graph_builder.add_node("second_level_retriever_node", second_level_retriever_node)
    graph_builder.add_node("rag_enhanced_response_node", rag_enhanced_response_node)

    # Define the enhanced flow
    # 1. Start with memory extraction
    graph_builder.add_edge(START, "memory_extraction_node")
    
    # 2. Determine response type (conversation, image, audio) - document processing removed
    graph_builder.add_edge("memory_extraction_node", "router_node")
    
    # 4. Inject context and memories
    graph_builder.add_edge("router_node", "context_injection_node")
    graph_builder.add_edge("context_injection_node", "memory_injection_node")
    
    # 5. Decide whether to use RAG
    graph_builder.add_edge("memory_injection_node", "rag_routing_decision_node")
    
    # 6. Route to appropriate node based on RAG decision and workflow type
    graph_builder.add_conditional_edges(
        "rag_routing_decision_node",
        should_use_rag,
        {
            "rag_level_decider_node": "rag_level_decider_node",
            "conversation_node": "conversation_node",
            "image_node": "image_node",
            "audio_node": "audio_node",
        }
    )
    
    # 7. Decide which RAG level to use
    graph_builder.add_conditional_edges(
        "rag_level_decider_node",
        decide_rag_level,
        {
            "first_level_retriever_node": "first_level_retriever_node",
            "second_level_retriever_node": "second_level_retriever_node",
            "conversation_node": "conversation_node",  # fallback if undecidable
        }
    )
    
    # 8. If using first-level RAG, decide between RAG-enhanced response or fallback
    graph_builder.add_conditional_edges(
        "first_level_retriever_node",
        should_use_rag_response,
        {
            "rag_enhanced_response_node": "rag_enhanced_response_node",
            "conversation_node": "conversation_node",
        }
    )
    
    # 9. If using second-level RAG, decide between RAG-enhanced response or fallback
    graph_builder.add_conditional_edges(
        "second_level_retriever_node",
        should_use_rag_response,
        {
            "rag_enhanced_response_node": "rag_enhanced_response_node",
            "conversation_node": "conversation_node",
        }
    )
    
    # 8. All response nodes lead to summarization check
    graph_builder.add_conditional_edges("conversation_node", should_summarize_conversation)
    graph_builder.add_conditional_edges("image_node", should_summarize_conversation)
    graph_builder.add_conditional_edges("audio_node", should_summarize_conversation)
    graph_builder.add_conditional_edges("rag_enhanced_response_node", should_summarize_conversation)
    
    # 9. End workflow
    graph_builder.add_edge("summarize_conversation_node", END)

    return graph_builder


# Import LangSmith configuration
from ai_companion.core.langsmith_config import create_tracer


# Backward compatibility - export both versions
def get_graph(use_rag: bool = True):
    """
    Get either the enhanced RAG-enabled graph or the original graph
    
    Args:
        use_rag: Whether to use the RAG-enhanced workflow
        
    Returns:
        Compiled graph
    """
    if use_rag:
        # Compile the graph on demand with LangSmith tracing
        tracer = create_tracer()
        if tracer:
            return create_enhanced_workflow_graph().compile(
                checkpointer=None,
                interrupt_before=["conversation_node", "image_node", "audio_node", "rag_enhanced_response_node"],
                interrupt_after=["conversation_node", "image_node", "audio_node", "rag_enhanced_response_node"],
                debug=True
            )
        else:
            return create_enhanced_workflow_graph().compile()
    else:
        # Import and return original graph for backward compatibility
        from ai_companion.graph import graph
        return graph 