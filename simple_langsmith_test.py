#!/usr/bin/env python3
"""
Simple LangSmith Test
"""

import os
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

def main():
    print("🧪 Simple LangSmith Test")
    print("=" * 30)
    
    # Check if .env file exists
    env_file = Path(".env")
    if env_file.exists():
        print("✅ .env file found")
    else:
        print("❌ .env file not found")
        print("📝 Copy env_template.txt to .env and add your API keys")
        return
    
    # Test basic imports
    try:
        from ai_companion.settings import settings
        print("✅ Settings imported successfully")
        print(f"   Project: {settings.LANGSMITH_PROJECT}")
        print(f"   API Key: {'Set' if settings.LANGSMITH_API_KEY else 'Not set'}")
    except Exception as e:
        print(f"❌ Failed to import settings: {e}")
        return
    
    # Test LangSmith config
    try:
        from ai_companion.core.langsmith_config import setup_langsmith
        print("✅ LangSmith config imported successfully")
        setup_langsmith()
    except Exception as e:
        print(f"❌ Failed to import LangSmith config: {e}")
        return
    
    print("\n🎯 LangSmith Configuration Complete!")
    print("📊 Your project will be traced in LangSmith dashboard")
    print("🔗 Visit: https://smith.langchain.com")

if __name__ == "__main__":
    main() 