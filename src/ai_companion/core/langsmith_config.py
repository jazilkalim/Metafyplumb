"""
LangSmith Configuration and Setup

This module handles LangSmith configuration for tracing, monitoring, and debugging
the LangGraph workflow and LangChain chains.
"""

import os
from typing import Optional
from langsmith import Client
from langchain_core.tracers import LangChainTracer

from ai_companion.settings import settings


def setup_langsmith() -> None:
    """
    Set up LangSmith tracing and monitoring.
    
    This function configures LangSmith for:
    - Tracing LangChain chains and LangGraph workflows
    - Monitoring performance and debugging
    - Storing traces in LangSmith dashboard
    """
    
    # Check if LangSmith is configured (try both LANGSMITH and LANGCHAIN prefixes)
    api_key = settings.LANGSMITH_API_KEY or settings.LANGCHAIN_API_KEY
    project_name = settings.LANGSMITH_PROJECT or settings.LANGCHAIN_PROJECT or "metafyplumb-agent"
    tracing_v2 = settings.LANGSMITH_TRACING_V2 or settings.LANGCHAIN_TRACING_V2
    endpoint = settings.LANGSMITH_ENDPOINT or settings.LANGCHAIN_ENDPOINT
    
    if not api_key:
        print("⚠️  LangSmith API key not found. Tracing will be disabled.")
        print("💡 Add LANGSMITH_API_KEY or LANGCHAIN_API_KEY to your .env file")
        return
    
    try:
        # Set environment variables for LangSmith
        os.environ["LANGCHAIN_API_KEY"] = api_key
        os.environ["LANGCHAIN_PROJECT"] = project_name
        os.environ["LANGCHAIN_TRACING_V2"] = str(tracing_v2).lower()
        os.environ["LANGCHAIN_ENDPOINT"] = endpoint
        
        # Initialize LangSmith client
        client = Client(
            api_key=api_key,
            api_url=endpoint
        )
        
        # Test connection
        try:
            # Try to get project info to test connection
            project = client.read_project(project_name=project_name)
            print(f"✅ LangSmith connected successfully!")
            print(f"📊 Project: {project.name}")
            print(f"🔗 Dashboard: https://smith.langchain.com/o/{project.organization_id}/p/{project.id}")
        except Exception as e:
            print(f"⚠️  Could not connect to existing project: {e}")
            print(f"📝 Creating new project: {project_name}")
            
            # Create new project if it doesn't exist
            try:
                project = client.create_project(
                    project_name=project_name,
                    description="AI Companion Agent with RAG and Memory Management"
                )
                print(f"✅ Created new LangSmith project: {project.name}")
            except Exception as create_error:
                print(f"❌ Failed to create project: {create_error}")
        
        print("🎯 LangSmith tracing enabled for:")
        print("   • LangChain chains and prompts")
        print("   • LangGraph workflow execution")
        print("   • RAG document retrieval")
        print("   • Memory operations")
        print("   • Model calls and responses")
        
    except Exception as e:
        print(f"❌ Failed to setup LangSmith: {e}")
        print("🔧 Tracing will be disabled. Check your API key and network connection.")


def get_langsmith_client() -> Optional[Client]:
    """
    Get LangSmith client instance.
    
    Returns:
        LangSmith Client instance or None if not configured
    """
    api_key = settings.LANGSMITH_API_KEY or settings.LANGCHAIN_API_KEY
    endpoint = settings.LANGSMITH_ENDPOINT or settings.LANGCHAIN_ENDPOINT
    
    if not api_key:
        return None
    
    try:
        return Client(
            api_key=api_key,
            api_url=endpoint
        )
    except Exception as e:
        print(f"❌ Failed to create LangSmith client: {e}")
        return None


def create_tracer() -> Optional[LangChainTracer]:
    """
    Create LangChain tracer for tracing.
    
    Returns:
        LangChainTracer instance or None if not configured
    """
    api_key = settings.LANGSMITH_API_KEY or settings.LANGCHAIN_API_KEY
    project_name = settings.LANGSMITH_PROJECT or settings.LANGCHAIN_PROJECT or "metafyplumb-agent"
    
    if not api_key:
        return None
    
    try:
        return LangChainTracer(
            project_name=project_name
        )
    except Exception as e:
        print(f"❌ Failed to create tracer: {e}")
        return None


def log_workflow_run(
    run_name: str,
    inputs: dict,
    outputs: dict,
    metadata: Optional[dict] = None
) -> None:
    """
    Log a workflow run to LangSmith.
    
    Args:
        run_name: Name of the workflow run
        inputs: Input data for the run
        outputs: Output data from the run
        metadata: Optional metadata for the run
    """
    client = get_langsmith_client()
    if not client:
        return
    
    project_name = settings.LANGSMITH_PROJECT or settings.LANGCHAIN_PROJECT or "metafyplumb-agent"
    
    try:
        client.create_run(
            project_name=project_name,
            name=run_name,
            inputs=inputs,
            outputs=outputs,
            metadata=metadata or {}
        )
    except Exception as e:
        print(f"❌ Failed to log workflow run: {e}")


def get_project_url() -> Optional[str]:
    """
    Get the URL to the LangSmith project dashboard.
    
    Returns:
        URL to the project dashboard or None if not configured
    """
    client = get_langsmith_client()
    if not client:
        return None
    
    project_name = settings.LANGSMITH_PROJECT or settings.LANGCHAIN_PROJECT or "metafyplumb-agent"
    
    try:
        project = client.read_project(project_name=project_name)
        return f"https://smith.langchain.com/o/{project.organization_id}/p/{project.id}"
    except Exception:
        return None


# Initialize LangSmith on module import
setup_langsmith() 