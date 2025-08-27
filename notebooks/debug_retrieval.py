# Test the document retrieval system
import os
import sys
sys.path.append('../src')

# Load environment from parent directory
try:
    from dotenv import load_dotenv
    load_dotenv('../.env')
    print('✅ Environment loaded')
except:
    print('❌ Could not load environment')

from ai_companion.modules.documents.document_store import get_document_store
from ai_companion.modules.documents.document_retriever import get_document_retriever

print('\n🔍 TESTING DOCUMENT STORE...')
print('=' * 40)

# Get instances
document_store = get_document_store()
retriever = get_document_retriever()

print(f'Collection name: {document_store.COLLECTION_NAME}')
print(f'Document count: {document_store.get_document_count()}')
print(f'Collection exists: {document_store._collection_exists()}')

# Test direct search
print('\n🔍 TESTING DIRECT SEARCH...')
try:
    query = 'How do I fix a leaking pipe?'
    query_embedding = document_store.model.encode(query)
    print(f'Query embedding shape: {query_embedding.shape}')
    
    # Direct Qdrant search
    results = document_store.client.search(
        collection_name=document_store.COLLECTION_NAME,
        query_vector=query_embedding.tolist(),
        limit=5,
    )
    
    print(f'Direct search results: {len(results)}')
    for i, hit in enumerate(results[:3]):
        print(f'  Result {i+1}: Score={hit.score:.4f}, Title={hit.payload.get("document_title", "Unknown")}')

except Exception as e:
    print(f'❌ Direct search error: {e}')
    import traceback
    traceback.print_exc()

# Test DocumentStore.search_documents method
print('\n🔍 TESTING DOCUMENT STORE SEARCH METHOD...')
try:
    chunks = document_store.search_documents(
        query=query,
        k=5,
        document_type=None
    )
    
    print(f'DocumentStore.search_documents results: {len(chunks)}')
    for i, chunk in enumerate(chunks[:3]):
        print(f'  Chunk {i+1}: Score={chunk.score:.4f}, Title={chunk.document_title}')

except Exception as e:
    print(f'❌ DocumentStore search error: {e}')
    import traceback
    traceback.print_exc()

# Test DocumentRetriever.retrieve_documents method
print('\n🔍 TESTING DOCUMENT RETRIEVER...')
try:
    result = retriever.retrieve_documents(
        query=query,
        k=5,
        filter_by_score=False  # No filtering for debugging
    )
    
    print(f'DocumentRetriever results: {len(result.chunks)}')
    print(f'Total results: {result.total_results}')
    print(f'Has results: {result.has_results}')
    
    for i, chunk in enumerate(result.chunks[:3]):
        print(f'  Retrieved {i+1}: Score={chunk.score:.4f}, Title={chunk.document_title}')

except Exception as e:
    print(f'❌ DocumentRetriever error: {e}')
    import traceback
    traceback.print_exc()

print('\n🎯 DIAGNOSIS COMPLETE') 