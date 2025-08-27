"""
Standalone Document Manager - Independent of chat workflow
"""
import asyncio
import logging
from pathlib import Path
from typing import Dict, List, Optional

from ai_companion.modules.documents.pdf_processor import PDFProcessor
from ai_companion.modules.documents.document_store import DocumentStore
from ai_companion.settings import settings

logger = logging.getLogger(__name__)


class StandaloneDocumentManager:
    """
    Standalone document manager that processes PDFs independently
    Can be triggered manually or via API, separate from chat flow
    """
    
    def __init__(self):
        self.pdf_processor = PDFProcessor()
        self.document_store = DocumentStore()
        self.pdf_folder = Path(settings.PDF_FOLDER_PATH)
        
    async def process_all_documents(self, force_reprocess: bool = False) -> Dict[str, any]:
        """
        Process all PDF documents in the folder
        
        Args:
            force_reprocess: If True, reprocess all documents even if already processed
            
        Returns:
            Processing results summary
        """
        results = {
            "processed_files": [],
            "skipped_files": [],
            "errors": [],
            "total_chunks": 0
        }
        
        try:
            # Ensure PDF folder exists
            self.pdf_folder.mkdir(parents=True, exist_ok=True)
            
            # Get all PDF files
            pdf_files = list(self.pdf_folder.glob("*.pdf"))
            
            if not pdf_files:
                logger.info("📁 No PDF files found in documents/pdfs/")
                return results
                
            logger.info(f"💾 Found {len(pdf_files)} PDF files to process...")
            
            # Get already processed files
            processed_files = set()
            if not force_reprocess:
                processed_files = await self._get_processed_files()
            
            for pdf_file in pdf_files:
                file_name = pdf_file.stem
                
                try:
                    # Skip if already processed and not forcing reprocess
                    if not force_reprocess and file_name in processed_files:
                        logger.info(f"⏭️ Skipping already processed: {file_name}")
                        results["skipped_files"].append(file_name)
                        continue
                    
                    logger.info(f"📄 Processing: {file_name}")
                    
                    # Process PDF
                    chunks = self.pdf_processor.process_pdf(str(pdf_file))
                    
                    if not chunks:
                        logger.warning(f"⚠️ No content extracted from {file_name}")
                        results["errors"].append(f"No content: {file_name}")
                        continue
                    
                    # Store in vector database
                    success = await self.document_store.store_documents(chunks)
                    
                    if success:
                        logger.info(f"✅ Successfully processed {file_name}: {len(chunks)} chunks")
                        results["processed_files"].append({
                            "file": file_name,
                            "chunks": len(chunks)
                        })
                        results["total_chunks"] += len(chunks)
                    else:
                        logger.error(f"❌ Failed to store {file_name}")
                        results["errors"].append(f"Storage failed: {file_name}")
                        
                except Exception as e:
                    logger.error(f"❌ Error processing {file_name}: {str(e)}")
                    results["errors"].append(f"{file_name}: {str(e)}")
            
            # Log summary
            logger.info(f"📊 Processing complete: {len(results['processed_files'])} processed, "
                       f"{len(results['skipped_files'])} skipped, {results['total_chunks']} total chunks")
                       
        except Exception as e:
            logger.error(f"❌ Document processing failed: {str(e)}")
            results["errors"].append(f"General error: {str(e)}")
            
        return results
    
    async def process_single_document(self, file_path: str) -> Dict[str, any]:
        """
        Process a single PDF document
        
        Args:
            file_path: Path to the PDF file
            
        Returns:
            Processing result
        """
        try:
            file_name = Path(file_path).stem
            logger.info(f"📄 Processing single document: {file_name}")
            
            # Process PDF
            chunks = self.pdf_processor.process_pdf(file_path)
            
            if not chunks:
                return {"success": False, "error": "No content extracted"}
            
            # Store in vector database
            success = await self.document_store.store_documents(chunks)
            
            if success:
                logger.info(f"✅ Successfully processed {file_name}: {len(chunks)} chunks")
                return {
                    "success": True,
                    "file": file_name,
                    "chunks": len(chunks)
                }
            else:
                return {"success": False, "error": "Storage failed"}
                
        except Exception as e:
            logger.error(f"❌ Error processing document: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def get_document_stats(self) -> Dict[str, any]:
        """
        Get statistics about processed documents
        
        Returns:
            Document statistics
        """
        try:
            # Get vector database stats
            stats = await self.document_store.get_collection_stats()
            
            # Get PDF folder stats
            pdf_files = list(self.pdf_folder.glob("*.pdf")) if self.pdf_folder.exists() else []
            
            return {
                "vector_db_documents": stats.get("points_count", 0),
                "pdf_files_in_folder": len(pdf_files),
                "pdf_files": [f.stem for f in pdf_files],
                "collection_exists": stats.get("collection_exists", False)
            }
            
        except Exception as e:
            logger.error(f"❌ Error getting document stats: {str(e)}")
            return {"error": str(e)}
    
    async def _get_processed_files(self) -> set:
        """
        Get list of already processed files from vector database
        
        Returns:
            Set of processed file names
        """
        try:
            # This would need to be implemented in DocumentStore
            # For now, return empty set to always process
            return set()
        except Exception:
            return set()


# Global instance for easy access (lazy loaded)
_document_manager = None

def get_document_manager():
    """Get or create the document manager singleton"""
    global _document_manager
    if _document_manager is None:
        _document_manager = StandaloneDocumentManager()
    return _document_manager


async def process_documents_command(force_reprocess: bool = False):
    """
    Standalone function to process documents - can be called from anywhere
    
    Args:
        force_reprocess: Whether to reprocess all documents
        
    Returns:
        Processing results
    """
    manager = get_document_manager()
    return await manager.process_all_documents(force_reprocess) 