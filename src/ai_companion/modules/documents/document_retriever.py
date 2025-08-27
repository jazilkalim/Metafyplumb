from typing import List, Optional, Dict, Any
import logging
from dataclasses import dataclass

from .document_store import DocumentStore, DocumentChunk, get_document_store
from ai_companion.settings import settings


@dataclass
class RetrievalResult:
    """Represents the result of a document retrieval operation."""
    
    chunks: List[DocumentChunk]
    query: str
    total_results: int
    has_results: bool
    formatted_context: str
    citations: List[str]
    
    @property
    def top_score(self) -> float:
        """Get the highest relevance score from retrieved chunks."""
        if not self.chunks:
            return 0.0
        return max(chunk.score for chunk in self.chunks if chunk.score is not None)
    
    @property
    def document_types(self) -> List[str]:
        """Get unique document types from retrieved chunks."""
        return list(set(chunk.document_type for chunk in self.chunks))


class DocumentRetriever:
    """A class to handle document retrieval and formatting for RAG."""
    
    def __init__(self, min_relevance_score: Optional[float] = None):
        """Initialize the document retriever.
        
        Args:
            min_relevance_score: Minimum relevance score to include chunks (defaults to settings value)
        """
        self.document_store = get_document_store()
        self.min_relevance_score = min_relevance_score or settings.DOCUMENT_MIN_RELEVANCE_SCORE
        self.logger = logging.getLogger(__name__)
    
    def retrieve_documents(
        self, 
        query: str, 
        k: int = 5, 
        document_type: Optional[str] = None,
        filter_by_score: bool = True
    ) -> RetrievalResult:
        """Retrieve relevant documents for a query.
        
        Args:
            query: The user's question or search query
            k: Maximum number of chunks to retrieve
            document_type: Filter by specific document type (optional)
            filter_by_score: Whether to filter results by minimum relevance score
            
        Returns:
            RetrievalResult object containing retrieved chunks and metadata
        """
        try:
            # Search document store
            raw_chunks = self.document_store.search_documents(
                query=query,
                k=k,
                document_type=document_type
            )
            
            self.logger.info(f"Raw search returned {len(raw_chunks)} chunks")
            
            # Log scores for debugging
            if raw_chunks:
                scores = [chunk.score for chunk in raw_chunks if chunk.score is not None]
                if scores:
                    self.logger.info(f"Score range: {min(scores):.3f} - {max(scores):.3f}")
            
            # Filter by relevance score if requested
            filtered_chunks = []
            if filter_by_score:
                for chunk in raw_chunks:
                    if chunk.score is not None and chunk.score >= self.min_relevance_score:
                        filtered_chunks.append(chunk)
                    elif chunk.score is not None:
                        self.logger.debug(f"Filtered out chunk with score {chunk.score:.3f} (below {self.min_relevance_score})")
            else:
                filtered_chunks = raw_chunks
                
            self.logger.info(f"After filtering: {len(filtered_chunks)} chunks (threshold: {self.min_relevance_score})")
            
            # Format context and citations
            formatted_context = self._format_chunks_for_context(filtered_chunks)
            citations = self._generate_citations(filtered_chunks)
            
            result = RetrievalResult(
                chunks=filtered_chunks,
                query=query,
                total_results=len(raw_chunks),
                has_results=len(filtered_chunks) > 0,
                formatted_context=formatted_context,
                citations=citations
            )
            
            self.logger.info(
                f"Retrieved {len(filtered_chunks)}/{len(raw_chunks)} relevant chunks for query: '{query[:50]}...'"
            )
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error retrieving documents: {e}")
            return RetrievalResult(
                chunks=[],
                query=query,
                total_results=0,
                has_results=False,
                formatted_context="",
                citations=[]
            )
    
    def _format_chunks_for_context(self, chunks: List[DocumentChunk]) -> str:
        """Format document chunks into context for the language model.
        
        Args:
            chunks: List of DocumentChunk objects
            
        Returns:
            Formatted context string
        """
        if not chunks:
            return ""
        
        context_parts = []
        
        # Group chunks by document for better organization
        docs_by_title = {}
        for chunk in chunks:
            title = chunk.document_title
            if title not in docs_by_title:
                docs_by_title[title] = []
            docs_by_title[title].append(chunk)
        
        # Format each document's chunks
        for doc_title, doc_chunks in docs_by_title.items():
            context_parts.append(f"\n--- From: {doc_title} ---")
            
            # Sort chunks by page number and chunk index
            sorted_chunks = sorted(
                doc_chunks, 
                key=lambda x: (x.page_number, x.chunk_index)
            )
            
            for i, chunk in enumerate(sorted_chunks):
                # Add section header if available
                section_info = ""
                if chunk.section:
                    section_info = f" ({chunk.section})"
                
                # Add page reference
                page_info = f"Page {chunk.page_number}"
                
                # Format chunk with metadata
                chunk_header = f"\n[{page_info}{section_info}]"
                context_parts.append(chunk_header)
                context_parts.append(chunk.text)
                
                # Add separator between chunks from same document
                if i < len(sorted_chunks) - 1:
                    context_parts.append("\n")
        
        return "\n".join(context_parts)
    
    def _generate_citations(self, chunks: List[DocumentChunk]) -> List[str]:
        """Generate citation strings for retrieved chunks.
        
        Args:
            chunks: List of DocumentChunk objects
            
        Returns:
            List of citation strings
        """
        citations = []
        
        # Group by document for cleaner citations
        docs_cited = set()
        
        for chunk in chunks:
            doc_title = chunk.document_title
            page_num = chunk.page_number
            
            # Create citation string
            if chunk.section:
                citation = f"{doc_title} - {chunk.section} (Page {page_num})"
            else:
                citation = f"{doc_title} (Page {page_num})"
            
            # Avoid duplicate citations for same document
            doc_key = f"{doc_title}_p{page_num}"
            if doc_key not in docs_cited:
                citations.append(citation)
                docs_cited.add(doc_key)
        
        return citations
    
    def search_by_document_type(self, query: str, document_types: List[str], k: int = 3) -> Dict[str, RetrievalResult]:
        """Search across multiple document types and return results grouped by type.
        
        Args:
            query: The search query
            document_types: List of document types to search
            k: Number of results per document type
            
        Returns:
            Dictionary mapping document type to RetrievalResult
        """
        results = {}
        
        for doc_type in document_types:
            result = self.retrieve_documents(
                query=query,
                k=k,
                document_type=doc_type,
                filter_by_score=True
            )
            results[doc_type] = result
        
        return results
    
    def get_context_for_technical_question(self, question: str) -> RetrievalResult:
        """Specialized retrieval for technical plumbing questions.
        
        Args:
            question: Technical question from user
            
        Returns:
            RetrievalResult with technical documentation
        """
        # Search repair manuals and installation guides first
        technical_types = ['repair_manual', 'installation_guide', 'troubleshooting']
        
        best_result = None
        best_score = 0.0
        
        # Try each technical document type
        for doc_type in technical_types:
            result = self.retrieve_documents(
                query=question,
                k=3,
                document_type=doc_type,
                filter_by_score=True
            )
            
            if result.has_results and result.top_score > best_score:
                best_result = result
                best_score = result.top_score
        
        # If no good technical results, try general search
        if not best_result or not best_result.has_results:
            best_result = self.retrieve_documents(
                query=question,
                k=5,
                filter_by_score=True
            )
        
        return best_result or RetrievalResult(
            chunks=[],
            query=question,
            total_results=0,
            has_results=False,
            formatted_context="",
            citations=[]
        )
    
    def get_context_for_product_question(self, question: str) -> RetrievalResult:
        """Specialized retrieval for product-related questions.
        
        Args:
            question: Product question from user
            
        Returns:
            RetrievalResult with product information
        """
        return self.retrieve_documents(
            query=question,
            k=5,
            document_type='product_catalog',
            filter_by_score=True
        )
    
    def get_retrieval_stats(self) -> Dict[str, Any]:
        """Get statistics about document retrieval capabilities.
        
        Returns:
            Dictionary with retrieval statistics
        """
        try:
            total_documents = self.document_store.get_document_count()
            
            return {
                "total_document_chunks": total_documents,
                "min_relevance_score": self.min_relevance_score,
                "available_document_types": [
                    "installation_guide",
                    "repair_manual", 
                    "product_catalog",
                    "plumbing_code",
                    "safety_guide",
                    "general"
                ],
                "collection_name": self.document_store.COLLECTION_NAME
            }
        except Exception as e:
            self.logger.error(f"Error getting retrieval stats: {e}")
            return {}


def get_document_retriever() -> DocumentRetriever:
    """Get a DocumentRetriever instance."""
    return DocumentRetriever() 