from langchain.chat_models import init_chat_model

from app.rag.knowledge_base import knowledge_base


def run_rag_agent(question: str) -> str:
    """Answer a question using only the business knowledge base."""
    documents = knowledge_base.search(question)

    if not documents:
        return (
            "I could not find relevant"
            "information in hte knowledge base."
        )

    context = "\n\n".join(document.page_ccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc)
