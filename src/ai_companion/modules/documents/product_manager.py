"""
Product Knowledge Manager - RAG system for product information
"""
import os
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

from ai_companion.modules.memory.long_term.vector_store import get_vector_store


@dataclass
class ProductSearchResult:
    """Result of product search operation"""
    success: bool
    query: str
    found_results: bool
    total_results: int
    filtered_results: int
    top_score: float
    context: str
    citations: List[str]
    chunks: List[Dict[str, Any]]
    error_message: Optional[str] = None


class ProductManager:
    """
    Product knowledge manager that handles:
    - Searching product information from products_knowledge collection
    - Providing RAG interface for product queries
    - Managing product knowledge base
    """
    
    def __init__(self, collection_name: str = "products_knowledge"):
        """
        Initialize Product Manager
        
        Args:
            collection_name: Name of the Qdrant collection for products
        """
        self.collection_name = collection_name
        self.logger = logging.getLogger(__name__)
        
        # Initialize vector store lazily (only when needed)
        self._vector_store = None
        
        # Check if collection exists (only if vector store is available)
        try:
            self._ensure_collection_exists()
        except Exception as e:
            self.logger.warning(f"⚠️ Could not initialize vector store: {e}")
    
    @property
    def vector_store(self):
        """Lazy initialization of vector store"""
        if self._vector_store is None:
            try:
                self._vector_store = get_vector_store()
            except Exception as e:
                self.logger.error(f"❌ Failed to initialize vector store: {e}")
                raise
        return self._vector_store
    
    def _ensure_collection_exists(self):
        """Ensure the products collection exists"""
        try:
            # Only check if vector store is available
            if self._vector_store is None:
                return
                
            collections = self.vector_store.client.get_collections()
            collection_names = [col.name for col in collections.collections]
            
            if self.collection_name not in collection_names:
                self.logger.warning(f"⚠️  Products collection '{self.collection_name}' not found")
                self.logger.info("💡 Please ensure the products_knowledge collection exists in Qdrant")
            else:
                self.logger.info(f"✅ Products collection '{self.collection_name}' found")
                
        except Exception as e:
            self.logger.error(f"❌ Error checking collection: {e}")
    
    def search_products(self, query: str, k: int = 5, min_score: float = 0.3) -> ProductSearchResult:
        """
        Search product knowledge base for relevant information
        
        Args:
            query: Search query
            k: Number of results to return
            min_score: Minimum similarity score threshold
            
        Returns:
            ProductSearchResult with search results
        """
        try:
            self.logger.info(f"🔍 Searching products for: '{query[:50]}...'")
            
            # Generate embedding for the query using OpenAI
            query_embedding = self.vector_store.get_query_embedding(query)
            
            # Search in products collection
            search_results = self.vector_store.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=k
            )
            
            # Filter results by score
            filtered_results = [r for r in search_results if r.score >= min_score]
            
            if filtered_results:
                # Format context from top results
                context_parts = []
                citations = []
                
                for i, result in enumerate(filtered_results):  # Use all filtered results for context
                    product_id = result.payload.get("product_id", f"Product_{i+1}")
                    text = result.payload.get("text", "")
                    
                    context_parts.append(f"**Product {i+1} ({product_id}):**\n{text}")
                    citations.append(f"Product: {product_id}")
                
                context = "\n\n".join(context_parts)
                top_score = filtered_results[0].score
                
                # Format chunks for detailed results
                chunks = []
                for result in filtered_results:
                    chunks.append({
                        "text": result.payload.get("text", ""),
                        "product_id": result.payload.get("product_id", ""),
                        "score": result.score,
                        "metadata": result.payload.get("metadata", {})
                    })
                
                self.logger.info(f"✅ Found {len(filtered_results)} relevant products (top score: {top_score:.3f})")
                
                return ProductSearchResult(
                    success=True,
                    query=query,
                    found_results=True,
                    total_results=len(search_results),
                    filtered_results=len(filtered_results),
                    top_score=top_score,
                    context=context,
                    citations=citations,
                    chunks=chunks
                )
            else:
                self.logger.info("❌ No relevant products found (below score threshold)")
                return ProductSearchResult(
                    success=True,
                    query=query,
                    found_results=False,
                    total_results=len(search_results),
                    filtered_results=0,
                    top_score=0.0,
                    context="",
                    citations=[],
                    chunks=[]
                )
                
        except Exception as e:
            self.logger.error(f"❌ Product search error: {e}")
            return ProductSearchResult(
                success=False,
                query=query,
                found_results=False,
                total_results=0,
                filtered_results=0,
                top_score=0.0,
                context="",
                citations=[],
                chunks=[],
                error_message=str(e)
            )
    
    def get_product_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the product knowledge base
        
        Returns:
            Dictionary with product statistics
        """
        try:
            collection_info = self.vector_store.client.get_collection(
                collection_name=self.collection_name
            )
            
            return {
                "collection_name": self.collection_name,
                "total_products": collection_info.points_count,
                "vectors_count": collection_info.vectors_count,
                "status": collection_info.status
            }
            
        except Exception as e:
            self.logger.error(f"❌ Stats error: {e}")
            return {"error": str(e)}
    
    def test_search(self, query: str = "toilet suite") -> Dict[str, Any]:
        """
        Test search functionality
        
        Args:
            query: Test query
            
        Returns:
            Dictionary with test results
        """
        result = self.search_products(query)
        
        return {
            "test_query": query,
            "success": result.success,
            "found_results": result.found_results,
            "total_results": result.total_results,
            "filtered_results": result.filtered_results,
            "top_score": result.top_score,
            "context_preview": result.context[:200] + "..." if result.context else "",
            "citations": result.citations[:3]  # Top 3 citations
        }


# Singleton pattern for easy access
_product_manager_instance = None

def get_product_manager() -> ProductManager:
    """Get or create the product manager singleton instance"""
    global _product_manager_instance
    if _product_manager_instance is None:
        _product_manager_instance = ProductManager()
    return _product_manager_instance 