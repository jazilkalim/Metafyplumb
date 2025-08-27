import os
import uuid
from dataclasses import dataclass
from datetime import datetime
from functools import lru_cache
from typing import List, Optional, Dict, Any

from ai_companion.settings import settings
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams, Filter, FieldCondition, MatchValue
from sentence_transformers import SentenceTransformer


@dataclass
class DocumentChunk:
    """Represents a document chunk in the vector store."""
    
    text: str
    metadata: Dict[str, Any]
    score: Optional[float] = None
    
    @property
    def document_title(self) -> str:
        return self.metadata.get("document_title", "Unknown Document")
    
    @property
    def page_number(self) -> Optional[int]:
        return self.metadata.get("page_number")
    
    @property
    def section(self) -> Optional[str]:
        return self.metadata.get("section")
    
    @property
    def document_type(self) -> str:
        return self.metadata.get("document_type", "general")
    
    @property
    def chunk_index(self) -> int:
        return self.metadata.get("chunk_index", 0)
    
    @property
    def chunk_id(self) -> str:
        return self.metadata.get("chunk_id", str(uuid.uuid4()))


class DocumentStore:
    """A class to handle document vector storage operations using Qdrant."""
    
    REQUIRED_ENV_VARS = ["QDRANT_URL", "QDRANT_API_KEY"]
    EMBEDDING_MODEL = "all-MiniLM-L6-v2"
    COLLECTION_NAME = "plumbing_documents"
    
    _instance: Optional["DocumentStore"] = None
    _initialized: bool = False
    
    def __new__(cls) -> "DocumentStore":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self) -> None:
        if not self._initialized:
            self._validate_env_vars()
            self.model = SentenceTransformer(self.EMBEDDING_MODEL)
            self.client = QdrantClient(url=settings.QDRANT_URL, api_key=settings.QDRANT_API_KEY)
            self._initialized = True
    
    def _validate_env_vars(self) -> None:
        """Validate that all required environment variables are set."""
        missing_vars = [var for var in self.REQUIRED_ENV_VARS if not os.getenv(var)]
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")
    
    def _collection_exists(self) -> bool:
        """Check if the document collection exists."""
        try:
            collections = self.client.get_collections().collections
            return any(col.name == self.COLLECTION_NAME for col in collections)
        except Exception as e:
            print(f"Error checking collection existence: {e}")
            return False
    
    def _create_collection(self) -> None:
        """Create a new collection for storing document chunks."""
        try:
            sample_embedding = self.model.encode("sample text")
            self.client.create_collection(
                collection_name=self.COLLECTION_NAME,
                vectors_config=VectorParams(
                    size=len(sample_embedding),
                    distance=Distance.COSINE,
                ),
            )
            print(f"Created collection: {self.COLLECTION_NAME}")
        except Exception as e:
            print(f"Error creating collection: {e}")
    
    def store_document_chunk(self, text: str, metadata: Dict[str, Any]) -> bool:
        """Store a document chunk in the vector store.
        
        Args:
            text: The text content of the document chunk
            metadata: Metadata about the chunk (document_title, page_number, etc.)
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            if not self._collection_exists():
                self._create_collection()
            
            # Generate embedding
            embedding = self.model.encode(text)
            
            # Create unique chunk ID if not provided
            if "chunk_id" not in metadata:
                metadata["chunk_id"] = str(uuid.uuid4())
            
            # Add timestamp
            metadata["timestamp"] = datetime.now().isoformat()
            
            # Prepare point
            point = PointStruct(
                id=str(uuid.uuid4()),
                vector=embedding.tolist(),
                payload={
                    "text": text,
                    **metadata
                }
            )
            
            # Store in Qdrant
            self.client.upsert(
                collection_name=self.COLLECTION_NAME,
                points=[point]
            )
            
            return True
            
        except Exception as e:
            print(f"Error storing document chunk: {e}")
            return False
    
    def search_documents(self, query: str, k: int = 5, document_type: Optional[str] = None) -> List[DocumentChunk]:
        """Search for relevant document chunks.
        
        Args:
            query: Text to search for
            k: Number of results to return
            document_type: Filter by document type (optional)
            
        Returns:
            List of DocumentChunk objects
        """
        try:
            if not self._collection_exists():
                return []
            
            # Generate query embedding
            query_embedding = self.model.encode(query)
            
            # Prepare filter if document_type specified
            query_filter = None
            if document_type:
                query_filter = Filter(
                    must=[
                        FieldCondition(
                            key="document_type",
                            match=MatchValue(value=document_type)
                        )
                    ]
                )
            
            # Search in Qdrant
            results = self.client.search(
                collection_name=self.COLLECTION_NAME,
                query_vector=query_embedding.tolist(),
                query_filter=query_filter,
                limit=k,
            )
            
            # Convert to DocumentChunk objects
            chunks = []
            for hit in results:
                chunk = DocumentChunk(
                    text=hit.payload["text"],
                    metadata={k: v for k, v in hit.payload.items() if k != "text"},
                    score=hit.score
                )
                chunks.append(chunk)
            
            return chunks
            
        except Exception as e:
            print(f"Error searching documents: {e}")
            print(f"Query: {query}")
            print(f"Collection exists: {self._collection_exists()}")
            import traceback
            traceback.print_exc()
            return []
    
    def get_document_count(self) -> int:
        """Get the total number of document chunks stored."""
        try:
            if not self._collection_exists():
                return 0
            
            collection_info = self.client.get_collection(self.COLLECTION_NAME)
            return collection_info.points_count
            
        except Exception as e:
            print(f"Error getting document count: {e}")
            return 0
    
    def delete_document(self, document_title: str) -> bool:
        """Delete all chunks from a specific document.
        
        Args:
            document_title: Title of the document to delete
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            if not self._collection_exists():
                return False
            
            # Create filter for the document
            delete_filter = Filter(
                must=[
                    FieldCondition(
                        key="document_title",
                        match=MatchValue(value=document_title)
                    )
                ]
            )
            
            # Delete matching points
            self.client.delete(
                collection_name=self.COLLECTION_NAME,
                points_selector=delete_filter
            )
            
            return True
            
        except Exception as e:
            print(f"Error deleting document: {e}")
            return False

    async def get_collection_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the document collection
        
        Returns:
            Dictionary with collection statistics
        """
        try:
            # Check if collection exists
            collections = self.client.get_collections()
            collection_exists = any(col.name == self.COLLECTION_NAME for col in collections.collections)
            
            if not collection_exists:
                return {
                    "collection_exists": False,
                    "points_count": 0,
                    "vector_size": 0
                }
            
            # Get collection info
            collection_info = self.client.get_collection(self.COLLECTION_NAME)
            
            return {
                "collection_exists": True,
                "points_count": collection_info.points_count,
                "vector_size": collection_info.config.params.vectors.size,
                "distance": collection_info.config.params.vectors.distance.name
            }
            
        except Exception as e:
            print(f"Error getting collection stats: {e}")
            return {
                "collection_exists": False,
                "points_count": 0,
                "error": str(e)
            }


@lru_cache
def get_document_store() -> DocumentStore:
    """Get or create the DocumentStore singleton instance."""
    return DocumentStore() 