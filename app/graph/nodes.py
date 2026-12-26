import re

from app.agents.data_agent import create_data_agent
from app.graph.state import AnalystState


def classify_question(
        state:AnalystState
)-> AnalystState:
    question = state["user_question"].lower()
    data_keywords = [
        "revenue",
        "profit",
        "rows",
        "columns",
        "average",
        "median",
        "maximum",
        "minimum",
        "mean",
        "correlation",
        "outlier",
        "missing",
        "duplicate",
        "dataset",
        "product",
        "region"
    ]


    is_data_question = any(
        keyword in question
        for keyword in data_keywords
    )

    intent = (
        "data"
        if is_data_question
        else "general"
    )

    return {
        **state,
        "intent": intent
    }


def run_data_agent(
    state: AnalystState
) -> AnalystState:

    dataset_id = state["dataset_id"]

    question = state["user_question"]

    agent = create_data_agent(
        dataset_id
    )

    history = [
        {"role": message["role"], "content": message["content"]}
        for message in state.get("chat_history", [])[-MAX_HISTORY_MESSAGES:]
        if message.get("role") in {"user", "assistant"} and message.get("content")
    ]

    result = agent.invoke(
        {
            "messages": history + [
                {
                    "role": "user",
                    "content": question,
                }
            ]
        }
    )

    answer = result["messages"][-1].content

    # Newer Gemini models can return a list of content parts.
    if isinstance(answer, list):
        answer = "".join(
            part.get("text", "") if isinstance(part, dict) else str(part)
            for part in answer
        )

    return {
        **state,
        "analysis_result": answer,
    }


def generate_final_answer(
    state: AnalystState
) -> AnalystState:

    return {
        **state,
        "final_answer": state["analysis_result"],
    }


def general_response(state: AnalystState) -> AnalystState:
    return {
        **state,
        "final_answer": (
            "Hi! I analyze your uploaded dataset. Ask me something "
            "like \"Which region has the highest revenue?\" or "
            "\"Are there any missing values?\""
        ),
    }


def route_question(state: AnalystState) -> str:
    return state["intent"]