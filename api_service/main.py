"""
FastAPI service exposing a single /chat endpoint for Node.js (or any client) to call.

This reuses the existing LangGraph workflow from src/ai_companion without Chainlit/UI.
"""
import os
import sys
from typing import List, Optional, Any, Dict
import json

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Ensure we can import from src/
# Prefer local api_service/src first (self-contained deployable)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
sys.path.insert(1, os.path.join(os.path.dirname(__file__), "..", "src"))

from ai_companion.core.path_fix import fix_python_paths
fix_python_paths()

from langchain_core.messages import HumanMessage, AIMessageChunk
from ai_companion.graph.enhanced_graph import create_enhanced_workflow_graph


class ChatRequest(BaseModel):
    # Either a single message or a list of messages. Minimal to start; can expand roles later
    message: Optional[str] = None
    messages: Optional[List[str]] = None
    thread_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    rag_level: Optional[str] = None
    used_documents: Optional[bool] = None
    sources: Optional[List[str]] = None
    collection_used: Optional[str] = None
    second_level_collection_used: Optional[str] = None


app = FastAPI(title="MetafyPlumb API", version="1.0.0")

# Allow all origins by default; lock down in real deployment
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Compile the workflow once at startup without a checkpointer for simplicity.
# If you need persistent short-term memory per thread_id, wire AsyncSqliteSaver here.
graph = create_enhanced_workflow_graph().compile(checkpointer=None)


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest) -> ChatResponse:
    # Normalize input messages
    if req.messages and len(req.messages) > 0:
        user_text = "\n".join(req.messages)
    elif req.message:
        user_text = req.message
    else:
        return ChatResponse(response="", rag_level=None)

    # Build LangChain messages
    lc_messages = [HumanMessage(content=user_text)]

    # If you later add checkpointer, provide config with thread_id here
    output_state: Dict[str, Any] = await graph.ainvoke({"messages": lc_messages})

    # Extract response and optional metadata
    response_text = ""
    try:
        # When response comes from conversation_node or rag_enhanced_response_node
        if output_state.get("messages"):
            last_msg = output_state["messages"][-1]
            response_text = getattr(last_msg, "content", "") or str(last_msg)
    except Exception:
        pass

    rag_level = output_state.get("rag_level")
    used_documents = output_state.get("used_documents")
    sources = output_state.get("document_citations") or output_state.get("second_level_document_citations") or []
    collection_used = output_state.get("collection_used")
    second_level_collection_used = output_state.get("second_level_collection_used")

    return ChatResponse(
        response=response_text or "",
        rag_level=rag_level,
        used_documents=used_documents,
        sources=sources,
        collection_used=collection_used,
        second_level_collection_used=second_level_collection_used,
    )


@app.get("/health")
async def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.post("/chat/stream")
async def chat_stream(req: ChatRequest) -> StreamingResponse:
    """Stream tokens as they are generated using Server-Sent Events (SSE).

    Client example (JavaScript):
        const es = new EventSource("/chat/stream", { withCredentials: false });
        // If posting JSON, use fetch with ReadableStream instead (see note below)

    Note: SSE is GET-only by spec. To keep the request body, we implement a POST
    endpoint that returns an SSE stream. Most browsers disallow POST + EventSource,
    so for browser clients use fetch() and read the streamed body.
    """

    # Normalize input messages
    if req.messages and len(req.messages) > 0:
        user_text = "\n".join(req.messages)
    elif req.message:
        user_text = req.message
    else:
        # Return an immediate empty SSE stream with done event
        async def empty_stream():
            yield "event: done\ndata: {}\n\n"

        return StreamingResponse(empty_stream(), media_type="text/event-stream")

    async def event_generator():
        lc_messages = [HumanMessage(content=user_text)]
        response_nodes = ["conversation_node", "rag_enhanced_response_node"]

        try:
            async for chunk in graph.astream(
                {"messages": lc_messages},
                stream_mode="messages",
            ):
                try:
                    node_name = chunk[1].get("langgraph_node")
                    if node_name in response_nodes and isinstance(chunk[0], AIMessageChunk):
                        token_text = chunk[0].content or ""
                        if token_text:
                            yield f"data: {json.dumps({'token': token_text})}\n\n"
                except Exception:
                    # Skip malformed chunks but keep the stream alive
                    continue
        finally:
            # Signal completion
            yield "event: done\ndata: {}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")

