#!/usr/bin/env python3
"""
Simple LangGraph Flow Diagram Creator

This script creates flow diagrams for the LangGraph workflow.
Run this script whenever you want to generate or update flow diagrams.
"""

import sys
import os
from pathlib import Path

# Add the parent directory to the path so we can import the generator
sys.path.append(str(Path(__file__).parent))

try:
    from generate_flow_diagram import main as generate_diagrams
except ImportError:
    print("❌ Error: Could not import the diagram generator.")
    print("Make sure generate_flow_diagram.py is in the same directory.")
    sys.exit(1)


def main():
    """Main function to create flow diagrams"""
    print("🎨 Creating LangGraph Flow Diagrams...")
    print("=" * 50)
    
    try:
        # Activate virtual environment if needed
        if os.path.exists(".venv"):
            print("🐍 Virtual environment detected")
        
        # Generate the diagrams
        generate_diagrams()
        
        print("\n" + "=" * 50)
        print("✅ Flow diagrams created successfully!")
        print("\n📁 Generated files:")
        
        # List generated files
        output_dir = Path("mermaid_diagrams")
        for file in output_dir.glob("*.md"):
            print(f"   • {file.name}")
        
        print(f"\n📊 Analysis data: {output_dir / 'analysis_data.json'}")
        print(f"\n🎯 Main diagram: {output_dir / 'langgraph_flow_diagram.md'}")
        
    except Exception as e:
        print(f"❌ Error creating diagrams: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main() 