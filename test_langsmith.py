#!/usr/bin/env python3
"""
Test LangSmith Configuration

This script tests the LangSmith setup and shows the dashboard URL.
"""

import os
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

def test_langsmith_config():
    """Test LangSmith configuration"""
    print("🧪 Testing LangSmith Configuration")
    print("=" * 50)
    
    # Test environment variables
    print("🔍 Checking environment variables:")
    
    langsmith_vars = [
        "LANGSMITH_API_KEY",
        "LANGSMITH_PROJECT", 
        "LANGSMITH_TRACING_V2",
        "LANGSMITH_ENDPOINT"
    ]
    
    for var in langsmith_vars:
        value = os.getenv(var)
        if value:
            if "API_KEY" in var:
                print(f"   ✅ {var}: {'*' * 10 + value[-4:]}")
            else:
                print(f"   ✅ {var}: {value}")
        else:
            print(f"   ❌ {var}: Not set")
    
    print()
    
    # Test LangSmith setup
    try:
        from ai_companion.core.langsmith_config import setup_langsmith, get_project_url
        from ai_companion.settings import settings
        
        print("🔧 Testing LangSmith setup...")
        setup_langsmith()
        
        print()
        print("📊 Project Information:")
        print(f"   Project Name: {settings.LANGSMITH_PROJECT}")
        print(f"   Tracing V2: {settings.LANGSMITH_TRACING_V2}")
        print(f"   Endpoint: {settings.LANGSMITH_ENDPOINT}")
        
        # Get dashboard URL
        dashboard_url = get_project_url()
        if dashboard_url:
            print(f"   🔗 Dashboard: {dashboard_url}")
        else:
            print("   ❌ Could not get dashboard URL")
            
    except Exception as e:
        print(f"❌ Error testing LangSmith: {e}")
    
    print()
    print("🎯 Next Steps:")
    print("1. Add your LangSmith API key to the .env file")
    print("2. Run this script again to verify connection")
    print("3. Start your application to see traces in LangSmith")
    print("4. Visit the dashboard URL to monitor your workflows")


def create_env_template():
    """Create a template .env file"""
    print("\n📝 Creating .env template...")
    
    env_template = """# LangSmith Configuration
LANGSMITH_API_KEY=your_langsmith_api_key_here
LANGSMITH_PROJECT=metafyplumb-agent
LANGSMITH_TRACING_V2=true
LANGSMITH_ENDPOINT=https://api.smith.langchain.com

# AI Model API Keys
GROQ_API_KEY=your_groq_api_key_here
ELEVENLABS_API_KEY=your_elevenlabs_api_key_here
ELEVENLABS_VOICE_ID=your_elevenlabs_voice_id_here
TOGETHER_API_KEY=your_together_api_key_here

# Vector Database Configuration
QDRANT_API_KEY=your_qdrant_api_key_here
QDRANT_URL=your_qdrant_url_here
QDRANT_PORT=6333
QDRANT_HOST=your_qdrant_host_here

# Model Names
TEXT_MODEL_NAME=llama-3.3-70b-versatile
SMALL_TEXT_MODEL_NAME=gemma2-9b-it
STT_MODEL_NAME=whisper-large-v3-turbo
TTS_MODEL_NAME=eleven_flash_v2_5
TTI_MODEL_NAME=black-forest-labs/FLUX.1-schnell-Free
ITT_MODEL_NAME=llama-3.2-90b-vision-preview

# Memory and Processing Settings
MEMORY_TOP_K=3
ROUTER_MESSAGES_TO_ANALYZE=3
TOTAL_MESSAGES_SUMMARY_TRIGGER=20
TOTAL_MESSAGES_AFTER_SUMMARY=5
SHORT_TERM_MEMORY_DB_PATH=short_term_memory/memory.db

# Document Processing Settings
DOCUMENT_CHUNK_SIZE=1000
DOCUMENT_CHUNK_OVERLAP=200
DOCUMENT_TOP_K=5
DOCUMENT_MIN_RELEVANCE_SCORE=0.3
"""
    
    # Write to .env.template file
    with open(".env.template", "w") as f:
        f.write(env_template)
    
    print("✅ Created .env.template file")
    print("📋 Copy this file to .env and add your actual API keys")


if __name__ == "__main__":
    test_langsmith_config()
    create_env_template() 