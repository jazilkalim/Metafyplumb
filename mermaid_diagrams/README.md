# Mermaid Diagrams for LangGraph Flow

This folder contains Mermaid diagrams and scripts for visualizing the LangGraph workflow in the AI Companion system.

## 📁 Folder Structure

```
mermaid_diagrams/
├── README.md                           # This file
├── langgraph_flow_diagram.md           # Main comprehensive flow diagram
├── generate_flow_diagram.py            # Advanced diagram generator script
├── create_flow_diagram.py              # Simple script to run diagram generation
├── analysis_data.json                  # Generated analysis data (auto-created)
├── main_workflow.md                    # Main workflow diagram (auto-generated)
├── node_details.md                     # Node details diagram (auto-generated)
├── state_flow.md                       # State flow diagram (auto-generated)
└── complete_analysis.md                # Complete analysis (auto-generated)
```

## 🚀 Quick Start

### Generate Flow Diagrams

To create or update flow diagrams, run:

```bash
# Activate virtual environment first
.venv\Scripts\activate  # Windows
# or
source .venv/bin/activate  # Linux/Mac

# Then run the diagram generator
python mermaid_diagrams/create_flow_diagram.py
```

### View Diagrams

The diagrams are in Markdown format with Mermaid syntax. You can view them in:

1. **GitHub**: GitHub natively renders Mermaid diagrams in markdown files
2. **VS Code**: Install the "Mermaid Preview" extension
3. **Online Mermaid Editor**: Copy the mermaid code to [mermaid.live](https://mermaid.live)

## 📊 Available Diagrams

### 1. Main Workflow Diagram (`langgraph_flow_diagram.md`)
The comprehensive overview of the entire LangGraph workflow including:
- Complete node flow from START to END
- RAG (Retrieval-Augmented Generation) integration
- Memory management flow
- Error handling and fallbacks
- State flow visualization

### 2. Auto-Generated Diagrams
These are created by the analysis script:

- **Main Workflow**: Basic workflow diagram
- **Node Details**: Detailed information about each node
- **State Flow**: How data flows through the state
- **Complete Analysis**: Summary of all components

## 🔧 Scripts

### `create_flow_diagram.py`
Simple script to generate all diagrams. Use this when you want to:
- Create diagrams for the first time
- Update diagrams after code changes
- Generate documentation

### `generate_flow_diagram.py`
Advanced script that:
- Analyzes the LangGraph codebase automatically
- Extracts node and edge information
- Generates multiple diagram types
- Saves analysis data for future use

## 📈 Diagram Types

### Flow Diagrams
Show the sequence of operations and decision points in the workflow.

### State Flow Diagrams
Visualize how data moves through the system state.

### Component Diagrams
Show the relationships between different system components.

### Error Handling Diagrams
Illustrate how the system handles failures and fallbacks.

## 🎨 Customization

### Adding New Diagrams
1. Create a new `.md` file in this folder
2. Use Mermaid syntax with the `mermaid` code block
3. Add it to the `generate_flow_diagram.py` script if you want it auto-generated

### Modifying Existing Diagrams
1. Edit the corresponding `.md` file
2. For auto-generated diagrams, modify the generator script
3. Re-run the generation script to update

### Mermaid Syntax
```mermaid
graph TD
    A[Start] --> B{Decision?}
    B -->|Yes| C[Action 1]
    B -->|No| D[Action 2]
    C --> E[End]
    D --> E
```

## 🔍 Analysis Features

The generator script automatically analyzes:

- **Nodes**: Function definitions ending with `_node`
- **Edges**: Conditional routing functions
- **State Fields**: Class attributes in `AICompanionState`
- **Graph Structure**: `add_node` and `add_edge` calls
- **Documentation**: Docstrings and comments

## 📝 Usage Examples

### Generate Diagrams After Code Changes
```bash
# After modifying nodes, edges, or state
python mermaid_diagrams/create_flow_diagram.py
```

### View Specific Diagram
```bash
# Open the main diagram in your default editor
code mermaid_diagrams/langgraph_flow_diagram.md
```

### Custom Analysis
```python
# Import and use the analyzer directly
from mermaid_diagrams.generate_flow_diagram import LangGraphAnalyzer

analyzer = LangGraphAnalyzer()
data = analyzer.analyze_codebase()
print(f"Found {len(data['nodes'])} nodes")
```

## 🐛 Troubleshooting

### Common Issues

1. **Import Error**: Make sure you're in the project root directory
2. **Virtual Environment**: Activate `.venv` before running scripts
3. **File Not Found**: Ensure the `src/ai_companion` directory exists
4. **Permission Error**: Check file permissions on the output directory

### Debug Mode
Add debug prints to the generator script:
```python
# In generate_flow_diagram.py
print(f"Analyzing file: {file_path}")
print(f"Found nodes: {nodes}")
```

## 📚 Related Documentation

- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Mermaid Documentation](https://mermaid.js.org/)
- [Project README](../README.md)
- [Development Plan](../notebooks/development_plan.md)

## 🤝 Contributing

When adding new nodes, edges, or modifying the workflow:

1. Update the code in `src/ai_companion/graph/`
2. Run the diagram generator
3. Review the generated diagrams
4. Update this README if needed
5. Commit both code and diagram changes

---

**Note**: Diagrams are automatically generated from the codebase. For the most accurate representation, always regenerate diagrams after making code changes. 