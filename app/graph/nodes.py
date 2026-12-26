import re

from app.agents.data_agent import create_data_agent
from app.graph.state import AnalystState

# Messages that are only a greeting or a thank-you get a short reply
# without calling the model. Everything else goes to the data agent,
# which decides from the dataset and its tools whether it can answer.
SMALL_TALK = re.compile(
    r"^\s*(hi|hello|hey|thanks|thank you|thank u|ok|okay|good (morning|afternoon|evening))"
    r"[\s!.,]*$",
    re.IGNORECASE,
)

MAX_HISTORY_MESSAGES = 10


def classify_question(
        state: AnalystState
) -> AnalystState:
    question = state.get("user_question", "")

    intent = (
        "general"
        if not question.strip() or SMALL_TALK.match(question)
        else "data"
    )

    return {
        **state,
        "intent": intent,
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
