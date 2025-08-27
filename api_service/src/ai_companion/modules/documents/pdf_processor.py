import os
import re
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
from dataclasses import dataclass
import logging

# We'll use PyMuPDF (fitz) for PDF processing - need to add to requirements
try:
    import fitz  # PyMuPDF
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

from .document_store import DocumentStore, get_document_store


@dataclass
class PDFChunk:
    """Represents a chunk of text from a PDF document."""
    
    text: str
    page_number: int
    document_title: str
    section: Optional[str] = None
    document_type: str = "general"
    chunk_index: int = 0
    
    def to_metadata(self) -> Dict[str, Any]:
        """Convert chunk to metadata dictionary for storage."""
        return {
            "document_title": self.document_title,
            "page_number": self.page_number,
            "section": self.section,
            "document_type": self.document_type,
            "chunk_index": self.chunk_index,
        }


class PDFProcessor:
    """A class to handle PDF document processing and chunking."""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """Initialize the PDF processor.
        
        Args:
            chunk_size: Maximum size of each text chunk
            chunk_overlap: Number of characters to overlap between chunks
        """
        if not PDF_AVAILABLE:
            raise ImportError("PyMuPDF (fitz) is required for PDF processing. Install with: pip install PyMuPDF")
        
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.logger = logging.getLogger(__name__)
        self.document_store = get_document_store()
    
    def extract_text_from_pdf(self, pdf_path: str) -> List[Tuple[str, int]]:
        """Extract text from PDF file.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            List of tuples (text, page_number)
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        pages_text = []
        
        try:
            doc = fitz.open(pdf_path)
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text = page.get_text()
                
                # Clean up the text
                text = self._clean_text(text)
                
                if text.strip():  # Only add non-empty pages
                    pages_text.append((text, page_num + 1))  # 1-based page numbering
            
            doc.close()
            
        except Exception as e:
            self.logger.error(f"Error extracting text from PDF {pdf_path}: {e}")
            raise
        
        return pages_text
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize extracted text.
        
        Args:
            text: Raw text from PDF
            
        Returns:
            Cleaned text
        """
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove page headers/footers (common patterns)
        text = re.sub(r'^Page \d+.*?\n', '', text, flags=re.MULTILINE)
        text = re.sub(r'\n.*?Page \d+$', '', text, flags=re.MULTILINE)
        
        # Remove excessive newlines
        text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
        
        # Strip leading/trailing whitespace
        text = text.strip()
        
        return text
    
    def _detect_sections(self, text: str) -> Optional[str]:
        """Attempt to detect section headers in text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Section name if detected, None otherwise
        """
        # Common plumbing manual section patterns
        section_patterns = [
            r'(?i)^(chapter \d+[:\-\s]+.+)$',
            r'(?i)^(\d+\.\s*.+)$',
            r'(?i)^([A-Z][A-Z\s]+)$',  # ALL CAPS headers
            r'(?i)^(installation|repair|maintenance|troubleshooting|safety|tools|materials).*$'
        ]
        
        lines = text.split('\n')[:3]  # Check first few lines
        
        for line in lines:
            line = line.strip()
            for pattern in section_patterns:
                match = re.match(pattern, line)
                if match and len(line) < 100:  # Reasonable header length
                    return match.group(1).strip()
        
        return None
    
    def _determine_document_type(self, file_path: str, text_sample: str) -> str:
        """Determine document type based on filename and content.
        
        Args:
            file_path: Path to the PDF file
            text_sample: Sample text from the document
            
        Returns:
            Document type string
        """
        filename = Path(file_path).stem.lower()
        text_lower = text_sample.lower()
        
        # Installation guides
        if any(term in filename for term in ['install', 'installation', 'setup']):
            return 'installation_guide'
        
        # Repair/maintenance manuals
        if any(term in filename for term in ['repair', 'maintenance', 'service', 'troubleshoot']):
            return 'repair_manual'
        
        # Product catalogs
        if any(term in filename for term in ['catalog', 'product', 'spec', 'specification']):
            return 'product_catalog'
        
        # Code/regulation documents
        if any(term in filename for term in ['code', 'regulation', 'standard', 'compliance']):
            return 'plumbing_code'
        
        # Safety guides
        if any(term in filename for term in ['safety', 'hazard', 'warning']):
            return 'safety_guide'
        
        # Content-based detection
        if any(term in text_lower for term in ['install', 'installation']):
            return 'installation_guide'
        elif any(term in text_lower for term in ['repair', 'fix', 'troubleshoot']):
            return 'repair_manual'
        elif any(term in text_lower for term in ['safety', 'caution', 'warning']):
            return 'safety_guide'
        
        return 'general'
    
    def chunk_text(self, text: str, page_number: int, document_title: str, document_type: str) -> List[PDFChunk]:
        """Split text into overlapping chunks.
        
        Args:
            text: Text to chunk
            page_number: Source page number
            document_title: Title of the document
            document_type: Type of the document
            
        Returns:
            List of PDFChunk objects
        """
        if len(text) <= self.chunk_size:
            section = self._detect_sections(text)
            return [PDFChunk(
                text=text,
                page_number=page_number,
                document_title=document_title,
                section=section,
                document_type=document_type,
                chunk_index=0
            )]
        
        chunks = []
        start = 0
        chunk_index = 0
        
        while start < len(text):
            end = start + self.chunk_size
            
            # Try to break at sentence boundary
            if end < len(text):
                # Look for sentence endings
                for i in range(end, max(end - 100, start), -1):
                    if text[i] in '.!?':
                        end = i + 1
                        break
            
            chunk_text = text[start:end].strip()
            
            if chunk_text:
                section = self._detect_sections(chunk_text)
                chunks.append(PDFChunk(
                    text=chunk_text,
                    page_number=page_number,
                    document_title=document_title,
                    section=section,
                    document_type=document_type,
                    chunk_index=chunk_index
                ))
                chunk_index += 1
            
            # Move start position with overlap
            start = end - self.chunk_overlap
            if start >= len(text):
                break
        
        return chunks
    
    def process_pdf(self, pdf_path: str, document_type: Optional[str] = None) -> bool:
        """Process a PDF file and store chunks in the document store.
        
        Args:
            pdf_path: Path to the PDF file
            document_type: Override document type detection
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Extract document title from filename
            document_title = Path(pdf_path).stem
            
            self.logger.info(f"Processing PDF: {document_title}")
            
            # Extract text from PDF
            pages_text = self.extract_text_from_pdf(pdf_path)
            
            if not pages_text:
                self.logger.warning(f"No text extracted from {pdf_path}")
                return False
            
            # Determine document type if not provided
            if document_type is None:
                text_sample = pages_text[0][0][:1000]  # First 1000 chars
                document_type = self._determine_document_type(pdf_path, text_sample)
            
            total_chunks = 0
            
            # Process each page
            for page_text, page_num in pages_text:
                # Split page into chunks
                chunks = self.chunk_text(page_text, page_num, document_title, document_type)
                
                # Store chunks in document store
                for chunk in chunks:
                    success = self.document_store.store_document_chunk(
                        text=chunk.text,
                        metadata=chunk.to_metadata()
                    )
                    
                    if success:
                        total_chunks += 1
                    else:
                        self.logger.error(f"Failed to store chunk from page {page_num}")
            
            self.logger.info(f"Successfully processed {document_title}: {total_chunks} chunks stored")
            return True
            
        except Exception as e:
            self.logger.error(f"Error processing PDF {pdf_path}: {e}")
            return False
    
    def process_directory(self, directory_path: str, document_type: Optional[str] = None) -> int:
        """Process all PDF files in a directory.
        
        Args:
            directory_path: Path to directory containing PDFs
            document_type: Override document type detection for all files
            
        Returns:
            Number of successfully processed files
        """
        if not os.path.exists(directory_path):
            raise FileNotFoundError(f"Directory not found: {directory_path}")
        
        pdf_files = list(Path(directory_path).glob("*.pdf"))
        
        if not pdf_files:
            self.logger.warning(f"No PDF files found in {directory_path}")
            return 0
        
        successful_count = 0
        
        for pdf_file in pdf_files:
            if self.process_pdf(str(pdf_file), document_type):
                successful_count += 1
        
        self.logger.info(f"Processed {successful_count}/{len(pdf_files)} PDF files")
        return successful_count
    
    def get_processing_stats(self) -> Dict[str, Any]:
        """Get statistics about processed documents.
        
        Returns:
            Dictionary with processing statistics
        """
        try:
            total_chunks = self.document_store.get_document_count()
            
            return {
                "total_chunks": total_chunks,
                "chunk_size": self.chunk_size,
                "chunk_overlap": self.chunk_overlap,
                "collection_name": self.document_store.COLLECTION_NAME
            }
        except Exception as e:
            self.logger.error(f"Error getting processing stats: {e}")
            return {} 