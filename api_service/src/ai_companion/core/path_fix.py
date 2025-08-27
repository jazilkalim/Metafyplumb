"""
Path fix module to ensure correct Python paths for the Metafyplumb project.
This prevents issues when copying projects with virtual environments.
"""

import sys
import os
from pathlib import Path
from typing import List


def fix_python_paths():
    """
    Fix Python paths to ensure the current project is prioritized.
    This should be called early in the application startup.
    """
    # Get the current project root (3 levels up from this file: src/ai_companion/core/)
    current_file = Path(__file__)
    project_root = current_file.parent.parent.parent.parent
    src_path = project_root / "src"
    
    # Remove any old project paths that might cause conflicts
    old_paths_to_remove = [
        "MetafyPlumb_Agent",  # Old project name
"metafyplumb-ai-assistant",  # Old project folder
        # Add any other old project identifiers here
    ]
    
    # Filter out problematic paths, but keep virtual environment paths
    cleaned_paths = []
    for path in sys.path:
        path_str = str(path)
        should_remove = any(old_name in path_str for old_name in old_paths_to_remove)
        
        # Don't remove virtual environment paths
        is_venv_path = ".venv" in path_str or "site-packages" in path_str
        
        if not should_remove or is_venv_path:
            cleaned_paths.append(path)
    
    # Ensure current project paths are at the top, but after virtual environment
    venv_paths = [p for p in cleaned_paths if ".venv" in str(p) or "site-packages" in str(p)]
    other_paths = [p for p in cleaned_paths if ".venv" not in str(p) and "site-packages" not in str(p)]
    
    new_paths = venv_paths + [str(src_path), str(project_root)] + other_paths
    
    # Update sys.path
    sys.path.clear()
    sys.path.extend(new_paths)
    
    return {
        "project_root": str(project_root),
        "src_path": str(src_path),
        "paths_cleaned": len(sys.path) - len(cleaned_paths),
        "total_paths": len(sys.path)
    }


def get_project_paths() -> dict:
    """
    Get the current project path information.
    """
    current_file = Path(__file__)
    project_root = current_file.parent.parent.parent.parent
    src_path = project_root / "src"
    
    return {
        "project_root": str(project_root),
        "src_path": str(src_path),
        "current_file": str(current_file),
        "python_paths": sys.path[:5]  # First 5 paths for debugging
    }


def verify_project_paths() -> bool:
    """
    Verify that the current project paths are correctly set.
    """
    try:
        # Try to import from the current project
        from ai_companion.graph.nodes import rag_level_decider_node
        return True
    except ImportError as e:
        print(f"❌ Path verification failed: {e}")
        return False


# Auto-fix paths when this module is imported
if __name__ != "__main__":
    fix_result = fix_python_paths()
    print(f"🔧 Auto-fixed Python paths: {fix_result['paths_cleaned']} old paths removed")


if __name__ == "__main__":
    # Test the path fixing
    print("🧪 Testing Path Fix Module")
    print("=" * 40)
    
    before_paths = sys.path[:3]
    print(f"📁 Before fix: {before_paths}")
    
    result = fix_python_paths()
    print(f"✅ Fix result: {result}")
    
    after_paths = sys.path[:3]
    print(f"📁 After fix: {after_paths}")
    
    if verify_project_paths():
        print("✅ Path verification successful!")
    else:
        print("❌ Path verification failed!") 