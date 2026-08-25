from langchain.chat_models import init_chat_model
from app.rag.knowledge_base import knowledge_base

model = init_chat_model(
    "google_genai: gemini-3.5-flash"
)

def run_rag_agent(question:str)->str:
    retriever = (knowledge_base.get_retriever())

    documents = retriever.invoke(
        question
    )
    if not documents:
        return (
            "I could not find relevant"
            "information in hte knowledge base."
        )

    context = "\n\n".join(document.page_ccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc)
