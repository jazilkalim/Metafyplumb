import logging
from typing import Dict, Any, List, Tuple, Optional

from ai_companion.graph.state import AICompanionState

logger = logging.getLogger(__name__)


def extract_product_context_from_messages(messages, max_messages=5):
    """Extract product context from recent messages using sliding window"""
    recent_messages = messages[-max_messages:] if len(messages) > max_messages else messages
    combined_context = " ".join([msg.content for msg in recent_messages])
    return combined_context


async def extract_product_info_from_search_results(search_result, user_query: str, product_context: str = "") -> Dict[str, Any]:
    """Use LLM to extract product information from search results"""
    try:
        if not search_result.found_results:
            return {"success": False, "error": "no_search_results"}
        
        # Get the top 3 search results for context
        top_results = search_result.chunks[:3]
        
        # Create a simple context string with just the text content
        search_context = ""
        for i, result in enumerate(top_results):
            search_context += f"\n--- Result {i+1} ---\n"
            search_context += f"{result}\n"
        
        logger.info(f"🔍 [PRODUCT EXTRACTION] Created search context with {len(top_results)} results")
        logger.info(f"🔍 [PRODUCT EXTRACTION] User query: '{user_query[:100]}...'")
        logger.info(f"🔍 [PRODUCT EXTRACTION] Product context: '{product_context[:100]}...'")
        
        # Use Groq model for product information extraction (faster and cost-effective)
        from ai_companion.graph.utils.helpers import get_chat_model
        from langchain_core.prompts import ChatPromptTemplate, HumanMessagePromptTemplate
        
        llm = get_chat_model(provider="groq", model_name="llama-3.1-8b-instant", temperature=0.1)
        
        prompt_template = ChatPromptTemplate.from_messages([
            ("system", 
             "You are a product information extractor. Based on the search results, user query, and conversation context, extract the most relevant product information.\n\n"
             "Your task is to identify the specific product the user is asking about and extract:\n"
             "- product_id: The unique identifier for the product\n"
             "- product_name: The name of the product\n"
             "- product_key: The product key/code\n\n"
             "Rules:\n"
             "1. Look for the most relevant product based on the user's query and conversation context\n"
             "2. Extract information from the search results\n"
             "3. If multiple products are found, choose the one that best matches the user's query and context\n"
             "4. If information is missing, use 'N/A' for that field\n\n"
             "Respond with ONLY a JSON object in this format:\n"
             "{{\n"
             '  "product_id": "extracted_id",\n'
             '  "product_name": "extracted_name",\n'
             '  "product_key": "extracted_key",\n'
             '  "confidence": "high/medium/low"\n'
             "}}"),
            HumanMessagePromptTemplate.from_template(
                "Conversation Context: {product_context}\n\n"
                "User Query: {user_query}\n\n"
                "Search Results:\n{search_context}\n\n"
                "Extract the product information:"
            )
        ])
        
        chain = prompt_template | llm
        
        response = await chain.ainvoke({
            "user_query": user_query,
            "search_context": search_context,
            "product_context": product_context
        })
        
        logger.info(f"🔍 [PRODUCT EXTRACTION] LLM response (Groq llama-3.1-8b-instant): '{response.content[:200]}...'")
        
        # Parse the JSON response
        import json
        import re
        
        # Try to extract JSON from the response
        json_match = re.search(r'\{.*\}', response.content, re.DOTALL)
        if json_match:
            try:
                product_info = json.loads(json_match.group())
                logger.info(f"✅ [PRODUCT EXTRACTION] Extracted product info: {product_info}")
                return {
                    "success": True,
                    "product_id": product_info.get("product_id", ""),
                    "product_name": product_info.get("product_name", ""),
                    "product_key": product_info.get("product_key", ""),
                    "confidence": product_info.get("confidence", "low")
                }
            except json.JSONDecodeError as e:
                logger.error(f"❌ [PRODUCT EXTRACTION] JSON parsing error: {e}")
                return {"success": False, "error": f"json_parsing_error: {e}"}
        else:
            logger.error(f"❌ [PRODUCT EXTRACTION] No JSON found in response: {response.content}")
            return {"success": False, "error": "no_json_in_response"}
            
    except Exception as e:
        logger.error(f"❌ [PRODUCT EXTRACTION] Error: {e}")
        return {"success": False, "error": str(e)}





def construct_detailed_docs_collection_name(product_id: str) -> str:
    """Construct the collection name for detailed documents of a specific product"""
    # Convert dashes to underscores in product_id
    normalized_id = product_id.replace("-", "_")
    return f"product_{normalized_id}_detailed_docs"


async def retrieve_detailed_documents(product_info: Dict[str, Any], user_query: str) -> Dict[str, Any]:
    """Retrieve detailed documents from product-specific collection"""
    try:
        product_id = product_info.get("product_id", "")
        if not product_id:
            logger.error("❌ [PHASE 2] No product_id provided for detailed document retrieval")
            return {
                "success": False,
                "error": "no_product_id",
                "documents": [],
                "context": "",
                "citations": []
            }
        
        # Construct collection name
        collection_name = construct_detailed_docs_collection_name(product_id)
        logger.info(f"🔍 [PHASE 2] Searching collection: {collection_name}")
        logger.info(f"🔍 [PHASE 2] User query for detailed docs: '{user_query[:100]}...'")
        
        # Get vector store using the same pattern as ProductManager
        from ai_companion.modules.documents.product_manager import get_product_manager
        product_manager = get_product_manager()
        vector_store = product_manager.vector_store
        
        # Generate embedding for the query
        query_embedding = vector_store.get_query_embedding(user_query)
        
        # Search in the product-specific collection
        search_results = vector_store.client.search(
            collection_name=collection_name,
            query_vector=query_embedding,
            limit=5
        )
        
        # Filter results by score threshold
        min_score = 0.001
        filtered_results = [r for r in search_results if r.score >= min_score]
        
        if not filtered_results:
            logger.info(f"❌ [PHASE 2] No detailed documents found in {collection_name} (below score threshold)")
            return {
                "success": False,
                "error": "no_documents_found",
                "documents": [],
                "context": "",
                "citations": [],
                "collection_name": collection_name
            }
        
        # Process search results
        documents = []
        context_parts = []
        citations = []
        
        for result in filtered_results:
            # Extract document content and metadata
            text = result.payload.get("text", "")
            metadata = result.payload.get("metadata", {})
            
            documents.append({
                "content": text,
                "metadata": metadata,
                "score": result.score
            })
            
            # Add to context (full document content)
            context_parts.append(f"Document: {text}")
            
            # Add citation
            file_name = metadata.get("file_name", "Unknown file")
            chunk_index = metadata.get("chunk_index", "Unknown chunk")
            citations.append(f"{file_name} (chunk {chunk_index})")
        
        # Combine context
        document_context = "\n\n".join(context_parts)
        
        logger.info(f"✅ [PHASE 2] Found {len(documents)} detailed documents in {collection_name} (top score: {filtered_results[0].score:.3f})")
        
        return {
            "success": True,
            "documents": documents,
            "context": document_context,
            "citations": citations,
            "collection_name": collection_name,
            "top_score": filtered_results[0].score if filtered_results else 0.0
        }
        
    except Exception as e:
        logger.error(f"❌ [PHASE 2] Detailed document retrieval error: {e}")
        return {
            "success": False,
            "error": str(e),
            "documents": [],
            "context": "",
            "citations": []
        }


 