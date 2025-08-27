#!/usr/bin/env python3
"""
LangGraph Flow Diagram Generator

This script analyzes the LangGraph codebase and generates Mermaid flow diagrams
automatically. It can be used to create visual representations of the workflow
for documentation and understanding the system architecture.
"""

import os
import re
import ast
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional
import json


class LangGraphAnalyzer:
    """Analyzes LangGraph code to extract workflow information"""
    
    def __init__(self, src_path: str = "src/ai_companion"):
        self.src_path = Path(src_path)
        self.nodes = {}
        self.edges = {}
        self.graph_structure = {}
        self.state_fields = set()
        
    def analyze_codebase(self) -> Dict:
        """Analyze the entire codebase to extract workflow information"""
        print("🔍 Analyzing LangGraph codebase...")
        
        # Analyze state structure
        self._analyze_state()
        
        # Analyze nodes
        self._analyze_nodes()
        
        # Analyze edges
        self._analyze_edges()
        
        # Analyze graph structure
        self._analyze_graph_structure()
        
        return {
            "nodes": self.nodes,
            "edges": self.edges,
            "graph_structure": self.graph_structure,
            "state_fields": list(self.state_fields)
        }
    
    def _analyze_state(self):
        """Analyze the state structure"""
        state_file = self.src_path / "graph" / "state.py"
        if state_file.exists():
            with open(state_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Extract class fields
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef) and node.name == "AICompanionState":
                    for item in node.body:
                        if isinstance(item, ast.AnnAssign) and hasattr(item, 'target'):
                            if hasattr(item.target, 'id'):
                                self.state_fields.add(item.target.id)
    
    def _analyze_nodes(self):
        """Analyze node definitions"""
        nodes_file = self.src_path / "graph" / "nodes.py"
        if nodes_file.exists():
            with open(nodes_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Find function definitions that are nodes
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    if node.name.endswith('_node'):
                        self.nodes[node.name] = {
                            "name": node.name,
                            "description": self._extract_docstring(node),
                            "async": node.name.startswith('async'),
                            "parameters": [arg.arg for arg in node.args.args]
                        }
    
    def _analyze_edges(self):
        """Analyze edge definitions"""
        edges_file = self.src_path / "graph" / "edges.py"
        if edges_file.exists():
            with open(edges_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    self.edges[node.name] = {
                        "name": node.name,
                        "description": self._extract_docstring(node),
                        "return_type": self._extract_return_type(node)
                    }
    
    def _analyze_graph_structure(self):
        """Analyze the graph structure and flow"""
        graph_file = self.src_path / "graph" / "graph.py"
        enhanced_graph_file = self.src_path / "graph" / "enhanced_graph.py"
        
        # Analyze both graph files
        for file_path in [graph_file, enhanced_graph_file]:
            if file_path.exists():
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Extract add_node calls
                node_pattern = r'graph_builder\.add_node\("([^"]+)",\s*([^)]+)\)'
                nodes = re.findall(node_pattern, content)
                
                # Extract add_edge calls
                edge_pattern = r'graph_builder\.add_edge\("([^"]+)",\s*"([^"]+)"\)'
                edges = re.findall(edge_pattern, content)
                
                # Extract conditional edges
                cond_edge_pattern = r'graph_builder\.add_conditional_edges\("([^"]+)",\s*([^)]+)\)'
                cond_edges = re.findall(cond_edge_pattern, content)
                
                self.graph_structure[file_path.name] = {
                    "nodes": nodes,
                    "edges": edges,
                    "conditional_edges": cond_edges
                }
    
    def _extract_docstring(self, node) -> str:
        """Extract docstring from AST node"""
        if node.body and isinstance(node.body[0], ast.Expr):
            if isinstance(node.body[0].value, ast.Str):
                return node.body[0].value.s
        return ""
    
    def _extract_return_type(self, node) -> str:
        """Extract return type annotation from function"""
        if node.returns:
            return ast.unparse(node.returns)
        return "Any"


class MermaidDiagramGenerator:
    """Generates Mermaid diagrams from analyzed LangGraph data"""
    
    def __init__(self, analysis_data: Dict):
        self.analysis_data = analysis_data
        self.nodes = analysis_data["nodes"]
        self.edges = analysis_data["edges"]
        self.graph_structure = analysis_data["graph_structure"]
    
    def generate_main_workflow_diagram(self) -> str:
        """Generate the main workflow diagram"""
        mermaid_code = """graph TD
    START([📥 START]) --> MEMORY_EXTRACT[🧠 Memory Extraction Node]
    MEMORY_EXTRACT --> DOC_PROCESS[📄 Document Processing Node]
    DOC_PROCESS --> ROUTER[🎯 Router Node]
    ROUTER --> CONTEXT_INJECT[🔄 Context Injection Node]
    CONTEXT_INJECT --> MEMORY_INJECT[💭 Memory Injection Node]
    MEMORY_INJECT --> RAG_ROUTING[🤔 RAG Routing Decision Node]
    
    RAG_ROUTING -->|Technical Question?| DOC_RETRIEVAL[📚 Document Retrieval Node]
    RAG_ROUTING -->|Regular Chat| CONVERSATION[💬 Conversation Node]
    RAG_ROUTING -->|Image Request| IMAGE[🖼️ Image Node]
    RAG_ROUTING -->|Audio Request| AUDIO[🎵 Audio Node]
    
    DOC_RETRIEVAL -->|Documents Found| RAG_RESPONSE[🎯 RAG Enhanced Response Node]
    DOC_RETRIEVAL -->|No Documents| CONVERSATION
    
    CONVERSATION --> SUMMARIZE_CHECK{📝 Should Summarize?}
    IMAGE --> SUMMARIZE_CHECK
    AUDIO --> SUMMARIZE_CHECK
    RAG_RESPONSE --> SUMMARIZE_CHECK
    
    SUMMARIZE_CHECK -->|Yes| SUMMARIZE[📋 Summarize Conversation Node]
    SUMMARIZE_CHECK -->|No| END([📤 END])
    
    SUMMARIZE --> END
    
    %% Styling
    classDef startEnd fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    classDef processNode fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef decisionNode fill:#fff3e0,stroke:#e65100,stroke-width:2px
    classDef responseNode fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
    
    class START,END startEnd
    class MEMORY_EXTRACT,DOC_PROCESS,ROUTER,CONTEXT_INJECT,MEMORY_INJECT,DOC_RETRIEVAL,SUMMARIZE processNode
    class RAG_ROUTING,SUMMARIZE_CHECK decisionNode
    class CONVERSATION,IMAGE,AUDIO,RAG_RESPONSE responseNode"""
        
        return mermaid_code
    
    def generate_node_details_diagram(self) -> str:
        """Generate a diagram showing node details"""
        mermaid_code = "graph LR\n"
        
        for node_name, node_info in self.nodes.items():
            display_name = node_name.replace('_', ' ').title()
            mermaid_code += f'    {node_name}["{display_name}<br/>📝 {node_info.get("description", "No description")[:50]}..."]\n'
        
        return mermaid_code
    
    def generate_state_flow_diagram(self) -> str:
        """Generate a diagram showing state flow"""
        state_fields = self.analysis_data["state_fields"]
        
        mermaid_code = "graph LR\n"
        mermaid_code += "    subgraph \"Input State\"\n"
        mermaid_code += "        MESSAGES[📨 Messages]\n"
        mermaid_code += "        USER_QUERY[❓ User Query]\n"
        mermaid_code += "    end\n\n"
        
        mermaid_code += "    subgraph \"Processing State\"\n"
        for field in state_fields:
            if field not in ['messages', 'summary']:
                icon = self._get_field_icon(field)
                mermaid_code += f"        {field.upper()}[{icon} {field.replace('_', ' ').title()}]\n"
        mermaid_code += "    end\n\n"
        
        mermaid_code += "    subgraph \"Output State\"\n"
        mermaid_code += "        RESPONSE[💬 AI Response]\n"
        mermaid_code += "        IMAGE_PATH[🖼️ Image Path]\n"
        mermaid_code += "        AUDIO_BUFFER[🎵 Audio Buffer]\n"
        mermaid_code += "        SUMMARY[📋 Summary]\n"
        mermaid_code += "    end\n\n"
        
        # Add connections
        mermaid_code += "    USER_QUERY --> MESSAGES\n"
        mermaid_code += "    MESSAGES --> RESPONSE\n"
        
        return mermaid_code
    
    def _get_field_icon(self, field: str) -> str:
        """Get appropriate icon for a state field"""
        icon_map = {
            'workflow': '🎯',
            'audio_buffer': '🎵',
            'image_path': '🖼️',
            'current_activity': '📅',
            'memory_context': '🧠',
            'use_rag': '🤔',
            'document_context': '📚',
            'document_citations': '📖',
            'retrieved_documents': '📄',
            'document_retrieval_success': '✅',
            'used_documents': '📋',
            'documents_processed': '📊',
            'chunks_created': '🔢'
        }
        return icon_map.get(field, '📝')
    
    def generate_complete_diagram(self) -> str:
        """Generate a complete diagram with all components"""
        return f"""# LangGraph Flow Analysis - Generated Diagram

## Main Workflow

```mermaid
{self.generate_main_workflow_diagram()}
```

## Node Details

```mermaid
{self.generate_node_details_diagram()}
```

## State Flow

```mermaid
{self.generate_state_flow_diagram()}
```

## Analysis Summary

### Nodes Found ({len(self.nodes)})
{chr(10).join([f"- **{name}**: {info.get('description', 'No description')}" for name, info in self.nodes.items()])}

### Edges Found ({len(self.edges)})
{chr(10).join([f"- **{name}**: {info.get('description', 'No description')}" for name, info in self.edges.items()])}

### State Fields ({len(self.analysis_data['state_fields'])})
{chr(10).join([f"- `{field}`" for field in self.analysis_data['state_fields']])}
"""


def main():
    """Main function to generate flow diagrams"""
    print("🚀 Starting LangGraph Flow Diagram Generation...")
    
    # Analyze the codebase
    analyzer = LangGraphAnalyzer()
    analysis_data = analyzer.analyze_codebase()
    
    # Generate diagrams
    generator = MermaidDiagramGenerator(analysis_data)
    
    # Create output directory
    output_dir = Path("mermaid_diagrams")
    output_dir.mkdir(exist_ok=True)
    
    # Generate and save diagrams
    diagrams = {
        "main_workflow.md": generator.generate_main_workflow_diagram(),
        "node_details.md": generator.generate_node_details_diagram(),
        "state_flow.md": generator.generate_state_flow_diagram(),
        "complete_analysis.md": generator.generate_complete_diagram()
    }
    
    for filename, content in diagrams.items():
        filepath = output_dir / filename
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"# {filename.replace('.md', '').replace('_', ' ').title()}\n\n")
            f.write(f"```mermaid\n{content}\n```\n")
        print(f"✅ Generated {filename}")
    
    # Save analysis data as JSON for future use
    analysis_file = output_dir / "analysis_data.json"
    with open(analysis_file, 'w', encoding='utf-8') as f:
        json.dump(analysis_data, f, indent=2)
    print(f"✅ Saved analysis data to {analysis_file}")
    
    print("\n🎉 Flow diagram generation complete!")
    print(f"📁 Diagrams saved in: {output_dir.absolute()}")


if __name__ == "__main__":
    main() 