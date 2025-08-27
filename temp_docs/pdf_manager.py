"""
PDF Processing Manager - Modular system for handling PDF documents
"""
import os
import time
from pathlib import Path
from typing import List, Dict, Any, Optional
import logging
from dataclasses import dataclass

from .pdf_processor import PDFProcessor
from .document_store import get_document_store
from .document_retriever import get_document_retriever


@dataclass
class ProcessingResult:
    """Result of PDF processing operation"""
    success: bool
    file_path: str
    document_title: str
    chunks_created: int
    error_message: Optional[str] = None


class PDFManager:
    """
    Modular PDF processing manager that handles:
    - Watching PDF directories
    - Processing new PDF files
    - Managing document storage
    - Providing retrieval interface
    """
    
    def __init__(self, 
                 pdf_directory: str = "documents/pdfs",
                 chunk_size: int = 1000,
                 chunk_overlap: int = 200):
        """
        Initialize PDF Manager
        
        Args:
            pdf_directory: Directory to watch for PDF files
            chunk_size: Size of text chunks
            chunk_overlap: Overlap between chunks
        """
        self.pdf_directory = Path(pdf_directory)
        self.logger = logging.getLogger(__name__)
        
        # Create directory if it doesn't exist
        self.pdf_directory.mkdir(parents=True, exist_ok=True)
        
        # Initialize components
        self.pdf_processor = PDFProcessor(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        self.document_store = get_document_store()
        self.document_retriever = get_document_retriever()
        
        # Track processed files
        self.processed_files = set()
        self._load_processed_files()
    
    def _load_processed_files(self):
        """Load list of already processed files to avoid reprocessing"""
        # For now, we'll track based on document store content
        # In future, could use a tracking file or database
        pass
    
    def get_unprocessed_files(self) -> List[Path]:
        """
        Get list of PDF files that haven't been processed yet
        
        Returns:
            List of unprocessed PDF file paths
        """
        pdf_files = list(self.pdf_directory.glob("*.pdf"))
        
        # Filter out already processed files
        unprocessed = []
        for pdf_file in pdf_files:
            if pdf_file.name not in self.processed_files:
                unprocessed.append(pdf_file)
        
        return unprocessed
    
    def process_single_pdf(self, pdf_path: Path, document_type: Optional[str] = None) -> ProcessingResult:
        """
        Process a single PDF file
        
        Args:
            pdf_path: Path to PDF file
            document_type: Optional document type override
            
        Returns:
            ProcessingResult with processing details
        """
        document_title = pdf_path.stem
        
        try:
            self.logger.info(f"📄 Processing: {document_title}")
            
            # Check if file exists
            if not pdf_path.exists():
                return ProcessingResult(
                    success=False,
                    file_path=str(pdf_path),
                    document_title=document_title,
                    chunks_created=0,
                    error_message="File not found"
                )
            
            # Get chunks count before processing
            chunks_before = self.document_store.get_document_count()
            
            # Process the PDF
            success = self.pdf_processor.process_pdf(str(pdf_path), document_type)
            
            if success:
                # Get chunks count after processing
                chunks_after = self.document_store.get_document_count()
                chunks_created = chunks_after - chunks_before
                
                # Mark as processed
                self.processed_files.add(pdf_path.name)
                
                self.logger.info(f"✅ Successfully processed {document_title}: {chunks_created} chunks")
                
                return ProcessingResult(
                    success=True,
                    file_path=str(pdf_path),
                    document_title=document_title,
                    chunks_created=chunks_created
                )
            else:
                return ProcessingResult(
                    success=False,
                    file_path=str(pdf_path),
                    document_title=document_title,
                    chunks_created=0,
                    error_message="PDF processing failed"
                )
                
        except Exception as e:
            self.logger.error(f"❌ Error processing {document_title}: {e}")
            return ProcessingResult(
                success=False,
                file_path=str(pdf_path),
                document_title=document_title,
                chunks_created=0,
                error_message=str(e)
            )
    
    def process_all_pdfs(self) -> List[ProcessingResult]:
        """
        Process all unprocessed PDF files in the directory
        
        Returns:
            List of ProcessingResult for each file
        """
        unprocessed_files = self.get_unprocessed_files()
        
        if not unprocessed_files:
            self.logger.info("📁 No new PDF files to process")
            return []
        
        self.logger.info(f"💾 Processing {len(unprocessed_files)} PDF files...")
        
        results = []
        for pdf_file in unprocessed_files:
            result = self.process_single_pdf(pdf_file)
            results.append(result)
            
            # Small delay between files to avoid overwhelming the system
            time.sleep(0.1)
        
        # Summary
        successful = sum(1 for r in results if r.success)
        total_chunks = sum(r.chunks_created for r in results if r.success)
        
        self.logger.info(f"📊 Processing complete: {successful}/{len(results)} files, {total_chunks} total chunks")
        
        return results
    
    def search_documents(self, query: str, k: int = 5) -> Dict[str, Any]:
        """
        Search processed documents for relevant information
        
        Args:
            query: Search query
            k: Number of results to return
            
        Returns:
            Dictionary with search results
        """
        try:
            result = self.document_retriever.retrieve_documents(
                query=query,
                k=k,
                filter_by_score=True
            )
            
            return {
                "query": result.query,
                "found_results": result.has_results,
                "total_results": result.total_results,
                "filtered_results": len(result.chunks),
                "top_score": result.top_score if result.has_results else 0.0,
                "context": result.formatted_context,
                "citations": result.citations,
                "chunks": [
                    {
                        "text": chunk.text,
                        "document": chunk.document_title,
                        "page": chunk.page_number,
                        "score": chunk.score
                    }
                    for chunk in result.chunks
                ]
            }
            
        except Exception as e:
            self.logger.error(f"❌ Search error: {e}")
            return {
                "query": query,
                "found_results": False,
                "error": str(e)
            }
    
    def get_processing_stats(self) -> Dict[str, Any]:
        """
        Get statistics about processed documents
        
        Returns:
            Dictionary with processing statistics
        """
        try:
            pdf_files = list(self.pdf_directory.glob("*.pdf"))
            total_chunks = self.document_store.get_document_count()
            
            return {
                "pdf_directory": str(self.pdf_directory),
                "total_pdf_files": len(pdf_files),
                "processed_files": len(self.processed_files),
                "total_chunks_in_db": total_chunks,
                "chunk_size": self.pdf_processor.chunk_size,
                "chunk_overlap": self.pdf_processor.chunk_overlap
            }
            
        except Exception as e:
            self.logger.error(f"❌ Stats error: {e}")
            return {"error": str(e)}


# Singleton pattern for easy access
_pdf_manager_instance = None

def get_pdf_manager() -> PDFManager:
    """Get or create the PDF manager singleton instance"""
    global _pdf_manager_instance
    if _pdf_manager_instance is None:
        _pdf_manager_instance = PDFManager()
    return _pdf_manager_instance 