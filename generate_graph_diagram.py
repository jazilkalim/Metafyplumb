#!/usr/bin/env python3
"""
Generate LangGraph Mermaid diagram for the RAG-enhanced workflow
"""
import os
import sys
sys.path.append('src')

from dotenv import load_dotenv
load_dotenv('.env')

def generate_langgraph_diagram():
    """Generate the actual LangGraph Mermaid diagram"""
    try:
        # Import the enhanced graph
        from ai_companion.graph.enhanced_graph import create_enhanced_workflow_graph
        
        print("🔄 Creating enhanced workflow graph...")
        graph = create_enhanced_workflow_graph().compile()
        
        print("🎨 Generating Mermaid diagram...")
        
        # Try to generate PNG (requires internet)
        try:
            from langchain_core.runnables.graph import MermaidDrawMethod
            from IPython.display import Image, display
            
            # Generate PNG using API
            png_data = graph.get_graph().draw_mermaid_png(
                draw_method=MermaidDrawMethod.API,
            )
            
            # Save to file
            with open("rag_workflow_diagram.png", "wb") as f:
                f.write(png_data)
            
            print("✅ Diagram saved as 'rag_workflow_diagram.png'")
            
        except Exception as e:
            print(f"⚠️  PNG generation failed: {e}")
            print("📝 Generating Mermaid text instead...")
            
            # Generate Mermaid text
            mermaid_text = graph.get_graph().draw_mermaid()
            
            with open("rag_workflow_diagram.mmd", "w") as f:
                f.write(mermaid_text)
            
            print("✅ Mermaid text saved as 'rag_workflow_diagram.mmd'")
            print("\n📋 Mermaid Diagram Text:")
            print("=" * 50)
            print(mermaid_text)
            
    except Exception as e:
        print(f"❌ Error generating diagram: {e}")
        import traceback
        traceback.print_exc()

def create_manual_flow_diagram():
    """Create a manual flow diagram showing the RAG workflow"""
    print("\n🎨 Manual RAG Workflow Diagram:")
    print("=" * 50)
    
    workflow_text = """
    RAG-Enhanced LangGraph Workflow:
    
    📥 START
    ↓
    🧠 Memory Extraction (extract context from conversation)
    ↓
    📄 Document Processing (process new PDFs)
    ↓
    🎯 Router (determine workflow type: conversation/image/audio)
    ↓
    🔄 Context Injection (add current activity)
    ↓
    💭 Memory Injection (add long-term memories)
    ↓
    🤔 RAG Routing Decision (technical question? use RAG : regular chat)
    ↓
    ┌─────────────────────────────────────────────────────────┐
    │                    CONDITIONAL ROUTING                   │
    │                                                         │
    │  Technical Question?     Regular Chat?    Media Request? │
    │          ↓                    ↓               ↓          │
    │   📚 Document Retrieval  💬 Conversation  🖼️ Image/Audio │
    │          ↓                    ↓               ↓          │
    │   🔍 Documents Found?         │               │          │
    │    ↓           ↓              │               │          │
    │ ✅ Yes      ❌ No           │               │          │
    │    ↓           ↓              │               │          │
    │ 🎯 RAG Enhanced ←──────────────┘               │          │
    │    Response                                    │          │
    │    (with citations)                            │          │
    └─────────────────────────────┬───────────────────┘
                                  ↓
    🔄 Should Summarize? (conditional check)
    ↓                    ↓
    ✅ Yes              ❌ No
    ↓                    ↓
    📝 Summarize         📤 END
    
    Key Features:
    • ✅ Automatic PDF processing from documents/pdfs/
    • ✅ Smart routing based on question type
    • ✅ Document-backed responses with citations
    • ✅ Graceful fallback to regular conversation
    • ✅ Real-time streaming responses
    • ✅ Memory and context preservation
    """
    
    print(workflow_text)

if __name__ == "__main__":
    print("🚀 RAG Workflow Diagram Generator")
    print("=" * 50)
    
    # Generate actual LangGraph diagram
    generate_langgraph_diagram()
    
    # Show manual flow description
    create_manual_flow_diagram()
    
    print("\n🎯 Summary:")
    print("✅ Your RAG system intelligently routes between:")
    print("   📚 Document-backed technical responses")
    print("   💬 Regular conversational responses") 
    print("   🖼️ Image/audio generation")
    print("✅ All with real-time streaming and citations!") 