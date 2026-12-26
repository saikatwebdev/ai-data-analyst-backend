from typing import TypedDict


class AnalystState(TypedDict, total=False):

    dataset_id: str

    user_question: str

    # Earlier turns of the conversation, as {"role": ..., "content": ...}
    chat_history: list[dict]

    intent: str

    analysis_result: str

    rag_result:str

    business_context: str

    insights: str

    final_answer: str
