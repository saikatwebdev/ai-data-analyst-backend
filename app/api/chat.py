from typing import Literal

from fastapi import APIRouter, HTTPException
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field

from app.graph.analyst_graph import create_analyst_graph
from app.services.dataset_store import get_dataset


router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)

graph = create_analyst_graph()


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    dataset_id: str
    message: str
    history: list[ChatMessage] = Field(default_factory=list)


@router.post("/")
async def chat(request: ChatRequest):

    df = get_dataset(request.dataset_id)

    if df is None:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    try:
        # The agent makes blocking model calls, so run it off the event loop.
        result = await run_in_threadpool(
            graph.invoke,
            {
                "dataset_id": request.dataset_id,
                "user_question": request.message,
                "chat_history": [m.model_dump() for m in request.history],
                "analysis_result": "",
                "business_context": "",
                "insights": "",
                "final_answer": "",
            },
        )
    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"The AI model could not answer: {error}",
        )

    return {
        "dataset_id": request.dataset_id,

        "question": request.message,

        "answer": result["final_answer"],
    }
