# Fixed Document Retrieval Test
import os
import sys
sys.path.append('../src')

# Load environment
try:
    from dotenv import load_dotenv
    load_dotenv('../.env')
    print('✅ Environment loaded')
except:
    print('❌ Could not load environment')

from ai_companion.modules.documents.document_store import get_document_store, DocumentChunk
from ai_companion.modules.documents.document_retriever import get_document_retriever
from sentence_transformers import SentenceTransformer

class FixedDocumentStore:
    """Fixed version that bypasses the collection existence check issue"""
    
    def __init__(self, original_store):
        self.original = original_store
        self.client = original_store.client
        self.model = original_store.model
        self.COLLECTION_NAME = original_store.COLLECTION_NAME
    
    def search_documents_fixed(self, query: str, k: int = 5, document_type=None):
        """Fixed search that doesn't rely on _collection_exists()"""
        try:
            print(f"🔍 Searching for: '{query}'")
            
            # Generate query embedding
            query_embedding = self.model.encode(query)
            print(f"✅ Generated embedding with shape: {query_embedding.shape}")
            
            # Search directly - don't check collection existence first
            results = self.client.search(
                collection_name=self.COLLECTION_NAME,
                query_vector=query_embedding.tolist(),
                limit=k,
            )
            
            print(f"✅ Raw search returned {len(results)} results")
            
            # Convert to DocumentChunk objects
            chunks = []
            for i, hit in enumerate(results):
                print(f"  Result {i+1}: Score={hit.score:.4f}")
                chunk = DocumentChunk(
                    text=hit.payload["text"],
                    metadata={k: v for k, v in hit.payload.items() if k != "text"},
                    score=hit.score
                )
                chunks.append(chunk)
            
            return chunks
            
        except Exception as e:
            print(f"❌ Search error: {e}")
            import traceback
            traceback.print_exc()
            return []

print('\n🔧 TESTING FIXED RETRIEVAL...')
print('=' * 50)

# Get original store
original_store = get_document_store()
print(f'Original document count: {original_store.get_document_count()}')

# Create fixed version
fixed_store = FixedDocumentStore(original_store)

# Test search
query = "How do I fix a leaking pipe?"
chunks = fixed_store.search_documents_fixed(query, k=5)

print(f'\n📊 RESULTS SUMMARY:')
print(f'Found {len(chunks)} chunks')

if chunks:
    print('\n📄 RETRIEVED DOCUMENTS:')
    for i, chunk in enumerate(chunks, 1):
        print(f'\n--- Chunk {i} ---')
        print(f'Score: {chunk.score:.4f}')
        print(f'Document: {chunk.document_title}')
        print(f'Type: {chunk.document_type}')
        print(f'Text: {chunk.text[:200]}...')
else:
    print('❌ No documents retrieved - deeper investigation needed')

# Test with different queries
test_queries = [
    "kitchen faucet installation",
    "toilet repair",
    "pipe materials",
    "plumbing tools"
]

print(f'\n🧪 TESTING MULTIPLE QUERIES...')
print('=' * 50)

for test_query in test_queries:
    print(f'\n🔍 Query: "{test_query}"')
    results = fixed_store.search_documents_fixed(test_query, k=2)
    if results:
        best_match = results[0]
        print(f'✅ Best match: {best_match.document_title} (Score: {best_match.score:.4f})')
    else:
        print('❌ No results')

print('\n🎯 DIAGNOSIS COMPLETE!')
print('If this works, the issue was with the _collection_exists() method.') 