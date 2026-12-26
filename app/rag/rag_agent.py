from langchain.chat_models import init_chat_model

from app.rag.knowledge_base import knowledge_base


def run_rag_agent(question: str) -> str:
    """Answer a question using only the business knowledge base."""
    documents = knowledge_base.search(question)

    if not documents:
        return (
            "I could not find relevant "
            "information in the knowledge base."
        )

    context = "\n\n".join(
        document.page_content
        for document in documents
    )

    model = init_chat_model(
        "google_genai:gemini-3.5-flash"
    )

    response = model.invoke(
        f"""
You are a business knowledge assistant.
Answer the user's question using only the provided context.
If the answer is not present in the context,
say that the information is not available.
Do not invent facts.

Context:
{context}

Question:
{question}
"""
    )

    return response.content
