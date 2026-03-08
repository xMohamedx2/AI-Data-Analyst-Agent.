"""API route: Chat with the AI agent about a dataset."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from agents.orchestrator import run_agent

router = APIRouter(tags=["chat"])


class ChatMessage(BaseModel):
    role: str = Field(..., pattern="^(user|assistant)$")
    content: str


class ChatRequest(BaseModel):
    file_id: str = Field(..., description="Dataset identifier from /api/upload")
    message: str = Field(..., min_length=1, max_length=2000)
    history: list[ChatMessage] = Field(default_factory=list, max_length=20)


class ChatResponse(BaseModel):
    text: str
    code: str | None = None
    chart_json: str | None = None
    execution_result: object = None
    tool_trace: list[dict] = Field(default_factory=list)


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Send a natural-language question to the AI agent.

    The agent will inspect the dataset, write analysis code, execute it,
    generate a chart (when appropriate), and return an explanation.
    """
    try:
        result = await run_agent(
            file_id=request.file_id,
            user_message=request.message,
            history=[m.model_dump() for m in request.history],
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return ChatResponse(**result)
