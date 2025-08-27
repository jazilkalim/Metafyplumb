#!/usr/bin/env python3
"""
Test script for ProductManager and first_level_retriever_node
"""

import asyncio
from ai_companion.graph.state import AICompanionState
from ai_companion.graph.nodes import first_level_retriever_node
from langchain_core.messages import HumanMessage

async def test_first_level_retriever():
    """Test the first level retriever node with ProductManager"""
    
    print("🧪 Testing First Level Retriever Node with ProductManager")
    print("=" * 60)
    
    # Create test state
    test_state = AICompanionState(
        messages=[
            HumanMessage(content="I need information about toilet suites")
        ]
    )
    
    try:
        # Test the first level retriever node
        result = first_level_retriever_node(test_state)
        
        print(f"✅ Node executed successfully")
        print(f"📊 Results:")
        print(f"   - Success: {result.get('document_retrieval_success', False)}")
        print(f"   - Collection: {result.get('collection_used', 'N/A')}")
        print(f"   - RAG Level: {result.get('rag_level', 'N/A')}")
        
        if result.get('document_retrieval_success'):
            print(f"   - Search Score: {result.get('document_search_score', 0.0):.3f}")
            print(f"   - Citations: {len(result.get('document_citations', []))}")
            print(f"   - Context Length: {len(result.get('document_context', ''))} chars")
            
            # Show first citation if available
            citations = result.get('document_citations', [])
            if citations:
                print(f"   - First Citation: {citations[0]}")
        else:
            print(f"   - Error: {result.get('document_retrieval_error', 'No error message')}")
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

def test_product_manager_directly():
    """Test ProductManager directly"""
    
    print("\n🔍 Testing ProductManager Directly")
    print("=" * 60)
    
    try:
        from ai_companion.modules.documents.product_manager import get_product_manager
        
        pm = get_product_manager()
        print(f"✅ ProductManager created")
        print(f"📊 Collection: {pm.collection_name}")
        
        # Test search
        test_query = "toilet suite"
        result = pm.search_products(test_query, k=3, min_score=0.3)
        
        print(f"🔍 Search Results for '{test_query}':")
        print(f"   - Success: {result.success}")
        print(f"   - Found Results: {result.found_results}")
        print(f"   - Total Results: {result.total_results}")
        print(f"   - Filtered Results: {result.filtered_results}")
        print(f"   - Top Score: {result.top_score:.3f}")
        
        if result.found_results:
            print(f"   - Context Preview: {result.context[:100]}...")
            print(f"   - Citations: {result.citations[:2]}")
        
    except Exception as e:
        print(f"❌ ProductManager test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🚀 Starting Product Retrieval Tests")
    print("=" * 60)
    
    # Test ProductManager directly
    test_product_manager_directly()
    
    # Test first level retriever node
    asyncio.run(test_first_level_retriever())
    
    print("\n✅ Tests completed!") 