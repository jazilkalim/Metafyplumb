import os
import logging
from uuid import uuid4
from typing import Dict, Any

from langchain_core.messages import AIMessage, HumanMessage, RemoveMessage
from langchain_core.runnables import RunnableConfig, Runnable
from langchain_core.prompts import ChatPromptTemplate, HumanMessagePromptTemplate
from langchain.schema import HumanMessage, AIMessage

from ai_companion.graph.state import AICompanionState
from ai_companion.modules.documents.pdf_manager import get_pdf_manager
from ai_companion.core.prompts import CHARACTER_CARD_PROMPT
from ai_companion.graph.utils.chains import (
    get_character_response_chain,
    get_router_chain,
)
from ai_companion.graph.utils.helpers import (
    get_chat_model,
    get_text_to_image_module,
    get_text_to_speech_module,
)
from ai_companion.modules.memory.long_term.memory_manager import get_memory_manager
from ai_companion.modules.schedules.context_generation import ScheduleContextGenerator
from ai_companion.settings import settings
from ai_companion.graph.node_utils import (
    extract_product_context_from_messages,
    retrieve_detailed_documents,
    extract_product_info_from_search_results
)


async def router_node(state: AICompanionState):
    #print(f"🔀 [ROUTER] Executing router_node")
    #chain = get_router_chain()
    #response = await chain.ainvoke({"messages": state["messages"][-settings.ROUTER_MESSAGES_TO_ANALYZE :]})
    #print(f"🔀 [ROUTER] Workflow type: {response.response_type}")
    #return {"workflow": response.response_type}
    return {"workflow": "conversation"}

def context_injection_node(state: AICompanionState):
    # print(f"🔀 [CONTEXT] Executing context_injection_node")
    # schedule_context = ScheduleContextGenerator.get_current_activity()
    # if schedule_context != state.get("current_activity", ""):
    #     apply_activity = True
    # else:
    #     apply_activity = False
    # print(f"🔀 [CONTEXT] Current activity: {schedule_context}")
    # return {"apply_activity": apply_activity, "current_activity": schedule_context}
    
    # Optimized: Always return False for apply_activity and empty string for current_activity
    return {"apply_activity": False, "current_activity": ""}


async def conversation_node(state: AICompanionState, config: RunnableConfig):
    current_activity = ScheduleContextGenerator.get_current_activity()
    memory_context = state.get("memory_context", "")

    chain = get_character_response_chain(state.get("summary", ""))

    # Add LangSmith tracing
    from ai_companion.core.langsmith_config import log_workflow_run
    
    try:
        response = await chain.ainvoke(
            {
                "messages": state["messages"],
                "current_activity": current_activity,
                "memory_context": memory_context,
            },
            config,
        )
        
        # Log the conversation run to LangSmith
        log_workflow_run(
            run_name="conversation_node",
            inputs={
                "messages": [str(msg) for msg in state["messages"][-3:]],
                "current_activity": current_activity,
                "memory_context": memory_context[:200] + "..." if len(memory_context) > 200 else memory_context
            },
            outputs={"response": response},
            metadata={
                "node_type": "conversation",
                "workflow": "ai_companion"
            }
        )
        
        return {"messages": AIMessage(content=response)}
    except Exception as e:
        # Log error to LangSmith
        log_workflow_run(
            run_name="conversation_node_error",
            inputs={
                "messages": [str(msg) for msg in state["messages"][-3:]],
                "current_activity": current_activity,
                "memory_context": memory_context[:200] + "..." if len(memory_context) > 200 else memory_context
            },
            outputs={"error": str(e)},
            metadata={
                "node_type": "conversation",
                "workflow": "ai_companion",
                "error": True
            }
        )
        raise


async def image_node(state: AICompanionState, config: RunnableConfig):
    current_activity = ScheduleContextGenerator.get_current_activity()
    memory_context = state.get("memory_context", "")

    chain = get_character_response_chain(state.get("summary", ""))
    text_to_image_module = get_text_to_image_module()

    scenario = await text_to_image_module.create_scenario(state["messages"][-5:])
    os.makedirs("generated_images", exist_ok=True)
    img_path = f"generated_images/image_{str(uuid4())}.png"
    await text_to_image_module.generate_image(scenario.image_prompt, img_path)

    # Inject the image prompt information as an AI message
    scenario_message = HumanMessage(content=f"<image attached by MetafyPlumb generated from prompt: {scenario.image_prompt}>")
    updated_messages = state["messages"] + [scenario_message]

    response = await chain.ainvoke(
        {
            "messages": updated_messages,
            "current_activity": current_activity,
            "memory_context": memory_context,
        },
        config,
    )

    return {"messages": AIMessage(content=response), "image_path": img_path}


async def audio_node(state: AICompanionState, config: RunnableConfig):
    current_activity = ScheduleContextGenerator.get_current_activity()
    memory_context = state.get("memory_context", "")

    chain = get_character_response_chain(state.get("summary", ""))
    text_to_speech_module = get_text_to_speech_module()

    response = await chain.ainvoke(
        {
            "messages": state["messages"],
            "current_activity": current_activity,
            "memory_context": memory_context,
        },
        config,
    )
    output_audio = await text_to_speech_module.synthesize(response)

    return {"messages": response, "audio_buffer": output_audio}


async def summarize_conversation_node(state: AICompanionState):
    model = get_chat_model()
    summary = state.get("summary", "")

    if summary:
        summary_message = (
            f"This is summary of the conversation to date between MetafyPlumb and the user: {summary}\n\n"
            "Extend the summary by taking into account the new messages above:"
        )
    else:
        summary_message = (
            "Create a summary of the conversation above between MetafyPlumb and the user. "
            "The summary must be a short description of the conversation so far, "
            "but that captures all the relevant information shared between MetafyPlumb and the user:"
        )

    messages = state["messages"] + [HumanMessage(content=summary_message)]
    response = await model.ainvoke(messages)

    delete_messages = [RemoveMessage(id=m.id) for m in state["messages"][: -settings.TOTAL_MESSAGES_AFTER_SUMMARY]]
    return {"summary": response.content, "messages": delete_messages}


async def memory_extraction_node(state: AICompanionState):
    """Extract and store important information from the last message and reset RAG state."""
    if not state["messages"]:
        return {}

    try:
        #memory_manager = get_memory_manager()
        #await memory_manager.extract_and_store_memories(state["messages"][-1])
        
        # Reset all RAG-related state variables for fresh conversation turn
        logger.info("🔄 [MEMORY EXTRACTION] Resetting RAG state variables for new conversation turn")
        
        return {
            # Reset first-level RAG variables
            "use_rag": False,
            "document_context": "",
            "document_citations": [],
            "retrieved_documents": [],
            "document_retrieval_success": False,
            "used_documents": False,
            "rag_level": "",
            "collection_used": "",
            "document_search_score": 0.0,
            "fallback_reason": None,
            
            # Reset second-level RAG product confirmation fields
            "pending_product_confirmation": False,
            "identified_product": None,
            "confirmation_message": "",
            "product_search_context": "",
            
            # Reset second-level RAG specific fields
            "second_level_product_id": None,
            "second_level_product_name": None,
            "second_level_product_key": None,
            "second_level_extraction_confidence": None,
            "second_level_collection_used": None,
            "second_level_document_context": "",
            "second_level_document_citations": [],
            "second_level_retrieved_documents": [],
            "second_level_document_search_score": 0.0,
            "second_level_fallback_reason": None
        }
    except Exception as e:
        # If memory storage fails, continue without storing memories
        # This prevents crashes during vector store initialization issues
        print(f"Memory storage failed, continuing: {e}")
        return {}


def memory_injection_node(state: AICompanionState):
    """Retrieve and inject relevant memories into the character card."""
    print(f"🔀 [MEMORY] Executing memory_injection_node")
    try:
        #memory_manager = get_memory_manager()

        # Get relevant memories based on recent conversation
        #recent_context = " ".join([m.content for m in state["messages"][-3:]])
        #memories = memory_manager.get_relevant_memories(recent_context)

        # Format memories for the character card
        #memory_context = memory_manager.format_memories_for_prompt(memories)

        #print(f"🔀 [MEMORY] Memory context length: {len(memory_context)}")
        #return {"memory_context": memory_context}
        #return {"memory_context": ""}
        return {"memory_context": "No memories available"}
    except Exception as e:
        # If memory retrieval fails, continue without memories
        # This prevents crashes during vector store initialization issues
        print(f"Memory retrieval failed, continuing without memories: {e}")
        return {"memory_context": ""}


# RAG (Retrieval-Augmented Generation) Nodes
logger = logging.getLogger(__name__)


def document_processing_node(state: AICompanionState) -> Dict[str, Any]:
    """Node that processes any new PDF documents in the documents/pdfs folder"""
    try:
        pdf_manager = get_pdf_manager()
        results = pdf_manager.process_all_pdfs()
        
        if results:
            successful = sum(1 for r in results if r.success)
            total_chunks = sum(r.chunks_created for r in results if r.success)
            logger.info(f"📄 Processed {successful} PDFs, created {total_chunks} chunks")
            return {"documents_processed": successful, "chunks_created": total_chunks}
        else:
            logger.debug("📁 No new documents to process")
            return {}
    except Exception as e:
        logger.error(f"❌ Document processing error: {e}")
        return {"document_processing_error": str(e)}


def first_level_retriever_node(state: AICompanionState) -> Dict[str, Any]:
    """Node that retrieves relevant documents from first-level vector DB (products_knowledge collection)"""
    try:
        if not state.get("messages"):
            return {}
            
        user_message = state["messages"][-1].content
        
        # Import ProductManager for first-level retrieval
        from ai_companion.modules.documents.product_manager import get_product_manager
        product_manager = get_product_manager()
        
        logger.info(f"🔍 [FIRST LEVEL] Searching products_knowledge for: '{user_message[:50]}...'")
        
        # Search the products_knowledge collection
        search_result = product_manager.search_products(query=user_message, k=10, min_score=0.2)
        
        if search_result.found_results:
            logger.info(f"✅ [FIRST LEVEL] Found {search_result.filtered_results} relevant products")
            return {
                "retrieved_documents": search_result.chunks,
                "document_context": search_result.context,
                "document_citations": search_result.citations,
                "document_retrieval_success": True,
                "document_search_score": search_result.top_score,
                "rag_level": "first_level",
                "collection_used": "products_knowledge"
            }
        else:
            logger.info("❌ [FIRST LEVEL] No relevant products found in products_knowledge")
            return {
                "document_retrieval_success": False,
                "document_context": "",
                "retrieved_documents": [],
                "document_citations": [],
                "rag_level": "first_level",
                "collection_used": "products_knowledge"
            }
    except Exception as e:
        logger.error(f"❌ [FIRST LEVEL] Product retrieval error: {e}")
        return {
            "document_retrieval_success": False,
            "document_retrieval_error": str(e),
            "document_context": "",
            "retrieved_documents": [],
            "document_citations": [],
            "rag_level": "first_level",
            "collection_used": "products_knowledge"
        }





async def second_level_retriever_node(state: AICompanionState) -> Dict[str, Any]:
    """Node that retrieves relevant documents from second-level vector DB (technical specs, installation guides, etc.)"""
    try:
        if not state.get("messages"):
            return {}
        
        # Extract context from recent messages using sliding window
        messages = state["messages"]
        product_context = extract_product_context_from_messages(messages, max_messages=5)
        user_query = messages[-1].content
        
        logger.info(f"🔍 [SECOND LEVEL] Step 1: Searching products_knowledge with context: '{product_context[:100]}...'")
        
        # Step 1: Search for products in product_knowledge collection
        from ai_companion.modules.documents.product_manager import get_product_manager
        product_manager = get_product_manager()
        
        search_result = product_manager.search_products(
            query=product_context, 
            k=5,  # Get more results for better context
            min_score=0.3
        )
        
        logger.info(f"🔍 [SECOND LEVEL] Step 1 Results - Found: {search_result.found_results}, Count: {len(search_result.chunks) if search_result.chunks else 0}")
        if search_result.chunks:
            logger.info(f"🔍 [SECOND LEVEL] Step 1 Top result score: {search_result.chunks[0].get('score', 'N/A') if search_result.chunks else 'N/A'}")
            logger.info(f"🔍 [SECOND LEVEL] Step 1 Top result preview: {str(search_result.chunks[0])[:200]}...")
        
        if not search_result.found_results:
            logger.info("❌ [SECOND LEVEL] Step 1 Failed: No products found in product_knowledge")
            return {
                "second_level_product_id": None,
                "second_level_product_name": None,
                "second_level_product_key": None,
                "second_level_extraction_confidence": None,
                "second_level_collection_used": "products_knowledge",
                "second_level_document_context": "",
                "second_level_document_citations": [],
                "second_level_retrieved_documents": [],
                "second_level_document_search_score": 0.0,
                "second_level_fallback_reason": "no_products_found",
                "rag_level": "second_level"
            }
        
        # Step 2: Use LLM to extract product information from search results
        logger.info("🔍 [SECOND LEVEL] Step 2: Extracting product information using LLM...")
        product_extraction_result = await extract_product_info_from_search_results(
            search_result=search_result,
            user_query=user_query,
            product_context=product_context
        )
        
        if not product_extraction_result["success"]:
            logger.error(f"❌ [SECOND LEVEL] Step 2 Failed: Product extraction failed: {product_extraction_result.get('error', 'Unknown error')}")
            return {
                "second_level_product_id": None,
                "second_level_product_name": None,
                "second_level_product_key": None,
                "second_level_extraction_confidence": None,
                "second_level_collection_used": "products_knowledge",
                "second_level_document_context": "",
                "second_level_document_citations": [],
                "second_level_retrieved_documents": [],
                "second_level_document_search_score": 0.0,
                "second_level_fallback_reason": f"product_extraction_failed: {product_extraction_result.get('error', 'Unknown error')}",
                "rag_level": "second_level"
            }
        
        product_id = product_extraction_result.get("product_id", "")
        product_name = product_extraction_result.get("product_name", "Unknown Product")
        product_key = product_extraction_result.get("product_key", "")
        confidence = product_extraction_result.get("confidence", "low")
        
        if not product_id or product_id == "N/A":
            logger.info("❌ [SECOND LEVEL] Step 2 Failed: No valid product_id extracted")
            return {
                "second_level_product_id": None,
                "second_level_product_name": product_name,
                "second_level_product_key": product_key,
                "second_level_extraction_confidence": confidence,
                "second_level_collection_used": "products_knowledge",
                "second_level_document_context": "",
                "second_level_document_citations": [],
                "second_level_retrieved_documents": [],
                "second_level_document_search_score": 0.0,
                "second_level_fallback_reason": "no_valid_product_id_extracted",
                "rag_level": "second_level"
            }
        
        logger.info(f"✅ [SECOND LEVEL] Step 2 Success: Extracted product: {product_name} (ID: {product_id}, Key: {product_key}, Confidence: {confidence})")
        
        # Step 3: Retrieve detailed documents from product-specific collection
        logger.info(f"🔍 [SECOND LEVEL] Step 3: Retrieving detailed documents for product_id: {product_id}")
        detailed_result = await retrieve_detailed_documents(
            {"product_id": product_id}, 
            user_query
        )
        
        if detailed_result["success"]:
            logger.info(f"✅ [SECOND LEVEL] Step 3 Success: Retrieved detailed documents from {detailed_result['collection_name']}")
            return {
                "second_level_product_id": product_id,
                "second_level_product_name": product_name,
                "second_level_product_key": product_key,
                "second_level_extraction_confidence": confidence,
                "second_level_collection_used": detailed_result["collection_name"],
                "second_level_document_context": detailed_result["context"],
                "second_level_document_citations": detailed_result["citations"],
                "second_level_retrieved_documents": detailed_result["documents"],
                "second_level_document_search_score": detailed_result["top_score"],
                "second_level_fallback_reason": None,
                "rag_level": "second_level"
            }
        else:
            logger.warning(f"⚠️ [SECOND LEVEL] Step 3 Failed: {detailed_result.get('error', 'Unknown error')}")
            return {
                "second_level_product_id": product_id,
                "second_level_product_name": product_name,
                "second_level_product_key": product_key,
                "second_level_extraction_confidence": confidence,
                "second_level_collection_used": detailed_result.get("collection_name", ""),
                "second_level_document_context": "",
                "second_level_document_citations": [],
                "second_level_retrieved_documents": [],
                "second_level_document_search_score": 0.0,
                "second_level_fallback_reason": f"detailed_docs_retrieval_failed: {detailed_result.get('error', 'Unknown error')}",
                "rag_level": "second_level"
            }
        
    except Exception as e:
        logger.error(f"❌ [SECOND LEVEL] Error during identification: {e}")
        return {
            "second_level_product_id": None,
            "second_level_product_name": None,
            "second_level_product_key": None,
            "second_level_extraction_confidence": None,
            "second_level_collection_used": "products_knowledge",
            "second_level_document_context": "",
            "second_level_document_citations": [],
            "second_level_retrieved_documents": [],
            "second_level_document_search_score": 0.0,
            "second_level_fallback_reason": f"error_during_identification: {str(e)}",
            "rag_level": "second_level"
        }


async def rag_level_decider_node(state: AICompanionState) -> Dict[str, Any]:
    """Use LLM to decide which RAG level to use based on query complexity and specificity."""
    import time
    start_time = time.time()
    
    try:
        if not state.get("messages"):
            return {"rag_level": "first_level"}

        user_message = state["messages"][-1].content.strip()

        # Modular LLM selection for RAG level decision
        # Can easily switch between providers and models by changing these lines
        RAG_LEVEL_DECIDER_PROVIDER = "groq"  # Options: "groq", "openai"
        RAG_LEVEL_DECIDER_MODEL = "llama-3.1-8b-instant"  # Specific model name for the provider
        # Alternative models: "llama-3.1-1b-instant", "mixtral-8x7b-32768"
        
        from ai_companion.graph.utils.helpers import get_chat_model
        
        if RAG_LEVEL_DECIDER_PROVIDER == "groq":
            # Use specified Groq model for RAG level decisions
            llm = get_chat_model(provider="groq", model_name=RAG_LEVEL_DECIDER_MODEL, temperature=0.1)
        else:
            # Use specified OpenAI model for RAG level decisions (fallback)
            llm = get_chat_model(provider="openai", model_name=RAG_LEVEL_DECIDER_MODEL, temperature=0.1)

        # LLM-based classification (fast, concise prompt)
        prompt_template = ChatPromptTemplate.from_messages([
            ("system", 
             "You are a RAG level classifier. Based on the user query, respond with ONLY ONE WORD:\n\n"
             "FIRST_LEVEL: General questions, product info, pricing, recommendations\n"
             "SECOND_LEVEL: Installation, technical specs, detailed instructions for specific products\n\n"
             "Respond: FIRST_LEVEL or SECOND_LEVEL"),
            HumanMessagePromptTemplate.from_template("Query: {user_input}")
        ])

        chain: Runnable = prompt_template | llm
        decision = await chain.ainvoke({"user_input": user_message})
        decision_text = decision.content.strip()
        rag_level = "first_level" if decision_text.upper() == "FIRST_LEVEL" else "second_level"
        
        elapsed_time = time.time() - start_time
        logger.info(f"🔀 RAG Level Decision: {rag_level.upper()} (LLM response: '{decision_text}', Provider: {RAG_LEVEL_DECIDER_PROVIDER}, Model: {RAG_LEVEL_DECIDER_MODEL}, Time: {elapsed_time:.2f}s)")

        return {"rag_level": rag_level}

    except Exception as e:
        logger.error(f"❌ RAG level decision error: {e}")
        return {"rag_level": "first_level"}  # Default to first level on error


async def rag_enhanced_response_node(state: AICompanionState) -> Dict[str, Any]:
    """Node that generates a response enhanced with document context"""
    try:
        rag_level = state.get("rag_level", "first_level")
        current_activity = state.get("current_activity", "")
        memory_context = state.get("memory_context", "")
        
        logger.info(f"🔍 [RAG ENHANCED] Node executed - RAG level: {rag_level}")
        
        # Use appropriate state variables based on RAG level
        if rag_level == "second_level":
            document_context = state.get("second_level_document_context", "")
            document_citations = state.get("second_level_document_citations", [])
            collection_used = state.get("second_level_collection_used", "")
            product_name = state.get("second_level_product_name", "")
            product_key = state.get("second_level_product_key", "")
            fallback_reason = state.get("second_level_fallback_reason", "")
            
            logger.info(f"🔍 [RAG ENHANCED] Second-level RAG - Collection: {collection_used}, Product: {product_name}, Fallback: {fallback_reason}")
            logger.info(f"🔍 [RAG ENHANCED] Second-level context length: {len(document_context)}")
        else:
            document_context = state.get("document_context", "")
            document_citations = state.get("document_citations", [])
            collection_used = state.get("collection_used", "")
            
            logger.info(f"🔍 [RAG ENHANCED] First-level RAG - Collection: {collection_used}")
            logger.info(f"🔍 [RAG ENHANCED] First-level context length: {len(document_context)}")
        
        enhanced_prompt = CHARACTER_CARD_PROMPT
        
        if document_context:
            enhanced_prompt += f"""

## 📚 Relevant Technical Documentation

Based on your query, I found the following relevant information from technical documents:

{document_context}

**IMPORTANT INSTRUCTIONS:**
- Base your response PRIMARILY on the information provided above
- Use specific details from the chunks to answer the user's question
- If the chunks contain relevant information, incorporate it directly into your response
- **PRODUCT RECOMMENDATIONS: Present ALL relevant products found in the chunks - do not limit to just 2 or 3**
- **INCLUDE ITEM CODES: Always mention the product ID/item code when available from the chunks**
- **COMPREHENSIVE LISTING: List as many relevant products as possible from the provided information**
- Do not make up information that is not present in the provided chunks
- If the chunks don't contain enough information to fully answer the question, acknowledge what you can answer and mention what additional information might be needed

Please use this information to provide accurate, detailed guidance while maintaining your professional plumbing expert personality.
"""
        else:
            # No document context available - provide fallback message
            fallback_message = f"I apologize, but I couldn't find any relevant technical documentation for your query: '{state['messages'][-1].content}'. I don't want to make up information, so I cannot provide a detailed response based on technical specifications. Please try rephrasing your question or ask about a different plumbing topic."
            
            return {
                "messages": AIMessage(content=fallback_message),
                "used_documents": False,
                "no_documents_found": True
            }
        
        messages = state["messages"].copy()
        system_content = enhanced_prompt.format(
            memory_context=memory_context,
            current_activity=current_activity
        )
        
        # Create a proper LangChain chain for streaming support
        from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
        from ai_companion.graph.utils.helpers import get_chat_model, AsteriskRemovalParser
        
        # Modular LLM selection for RAG enhanced responses
        # Can easily switch between providers and models by changing these lines
        RAG_RESPONSE_PROVIDER = "openai"  # Options: "groq", "openai"
        RAG_RESPONSE_MODEL = "gpt-4o-mini"  # Specific model name for the provider
        
        if RAG_RESPONSE_PROVIDER == "groq":
            # Use specified Groq model for RAG enhanced responses
            model = get_chat_model(provider="groq", model_name=RAG_RESPONSE_MODEL, temperature=0.7)
        else:
            # Use specified OpenAI model for RAG enhanced responses (fallback)
            model = get_chat_model(provider="openai", model_name=RAG_RESPONSE_MODEL, temperature=0.7)
        prompt = ChatPromptTemplate.from_messages([
            ("system", enhanced_prompt),
            MessagesPlaceholder(variable_name="messages"),
        ])
        
        chain = prompt | model | AsteriskRemovalParser()
        
        response = await chain.ainvoke({
            "messages": messages,
            "memory_context": memory_context,
            "current_activity": current_activity
        })
        
        # Add citations to the response
        if document_citations:
            response += "\n\n📖 **Sources:**\n"
            for citation in document_citations[:3]:
                response += f"• {citation}\n"
        
        # Add second-level specific information if available
        if rag_level == "second_level" and product_name and product_key:
            response += f"\n\n🔍 **Product Information:** {product_name} (Key: {product_key})"
        
        logger.info(f"✅ Generated RAG-enhanced response (used {len(document_citations)} sources, level: {rag_level})")
        
        return {
            "messages": AIMessage(content=response),
            "used_documents": len(document_citations) > 0,
            "sources_count": len(document_citations)
        }
        
    except Exception as e:
        logger.error(f"❌ RAG response generation error: {e}")
        try:
            # Fallback to regular conversation chain
            from ai_companion.graph.utils.chains import get_character_response_chain
            chain = get_character_response_chain(state.get("summary", ""))
            response = await chain.ainvoke({
                "messages": state["messages"],
                "current_activity": state.get("current_activity", ""),
                "memory_context": state.get("memory_context", ""),
            })
            return {
                "messages": AIMessage(content=response),
                "used_documents": False,
                "rag_fallback": True
            }
        except Exception as fallback_error:
            logger.error(f"❌ Even fallback response failed: {fallback_error}")
            return {
                "messages": AIMessage(content="I apologize, but I'm experiencing technical difficulties. Please try again."),
                "used_documents": False,
                "rag_error": True
            }


# def rag_routing_decision_node(state: AICompanionState) -> Dict[str, Any]:
#     """Node that decides whether to use RAG or regular conversation flow"""
#     try:
#         if not state.get("messages"):
#             return {"use_rag": False}
            
#         user_message = state["messages"][-1].content.lower()
        
#         technical_keywords = [
#             "how to", "how do", "what is", "explain", "guide", "steps", 
#             "procedure", "process", "install", "repair", "fix", "troubleshoot",
#             "maintenance", "replace", "adjust", "calibrate", "measure",
#             "code", "regulation", "standard", "specification", "manual"
#         ]
        
#         use_rag = any(keyword in user_message for keyword in technical_keywords)
        
#         if len(user_message.split()) > 5:
#             use_rag = True
            
#         logger.info(f"🤔 RAG routing decision: {'Use RAG' if use_rag else 'Regular conversation'}")
        
#         return {"use_rag": use_rag}
        
#     except Exception as e:
#         logger.error(f"❌ RAG routing error: {e}")
#         return {"use_rag": False}


async def rag_routing_decision_node(state: AICompanionState) -> Dict[str, Any]:
    """Use LLM to decide whether to route to RAG based on message intent."""
    print(f"🔀 [RAG ROUTING] Node executed!")
    try:
        if not state.get("messages"):
            print("🔀 [RAG ROUTING] No messages, defaulting to no RAG")
            return {"use_rag": False}

        user_message = state["messages"][-1].content.strip()
        print(f"🔀 [RAG ROUTING] Analyzing message: '{user_message[:100]}...'")

        # Modular LLM selection for RAG routing decision
        # Can easily switch between providers and models by changing these lines
        RAG_ROUTING_PROVIDER = "openai"  # Options: "groq", "openai"
        RAG_ROUTING_MODEL = "gpt-4o-mini"  # Specific model name for the provider
        
        from ai_companion.graph.utils.helpers import get_chat_model
        
        if RAG_ROUTING_PROVIDER == "groq":
            # Use specified Groq model for RAG routing decisions
            llm = get_chat_model(provider="groq", model_name=RAG_ROUTING_MODEL, temperature=0.1)
        else:
            # Use specified OpenAI model for RAG routing decisions (fallback)
            llm = get_chat_model(provider="openai", model_name=RAG_ROUTING_MODEL, temperature=0.1)

        prompt_template = ChatPromptTemplate.from_messages([
            ("system", 
             "You are Metafy Plumb, a plumbing assistant with access to product catalogs including valves, toilets, and more. "
             "Each product has associated PDFs for technical specs, installation guides, SOPs, etc.\n\n"
             "Determine whether the user's query requires consulting the RAG system.\n"
             "- If the query is about product availability, pricing, specific recommendations, or installation guides, return 'RAG'.\n"
             "- If it's a generic plumbing question or a general capability inquiry, return 'NO_RAG'.\n"
             "Respond with only one word: 'RAG' or 'NO_RAG'."),
            HumanMessagePromptTemplate.from_template("{user_input}")
        ])

        chain: Runnable = prompt_template | llm

        # Use async invocation for consistency
        decision = await chain.ainvoke({"user_input": user_message})
        decision_text = decision.content.strip()

        use_rag = decision_text.upper() == "RAG"

        print(f"🔀 [RAG ROUTING] LLM decision: {'Use RAG' if use_rag else 'Regular conversation'} (LLM response: '{decision_text}', Provider: {RAG_ROUTING_PROVIDER}, Model: {RAG_ROUTING_MODEL})")

        return {"use_rag": use_rag}

    except Exception as e:
        print(f"❌ [RAG ROUTING] LLM RAG routing error: {e}")
        return {"use_rag": False}


def reset_node(state: AICompanionState) -> Dict[str, Any]:
    """
    Reset the graph state to initial values.
    
    This node clears all conversation history and resets the state
    to allow for a fresh conversation start.
    """
    return {
        "messages": [],
        "summary": "",
        "workflow": "conversation",
        "audio_buffer": None,
        "image_path": None,
        "current_activity": "",
        "apply_activity": False,
        "memory_context": "",
        "use_rag": False,
        "document_context": "",
        "document_citations": [],
        "retrieved_documents": [],
        "document_retrieval_success": False,
        "used_documents": False,
        "documents_processed": 0,
        "chunks_created": 0,
        "on_topic": "",
        "rephrased_question": "",
        "proceed_to_generate": False,
        "rephrase_count": 0,
        "question": None,
        "documents": []
    }
