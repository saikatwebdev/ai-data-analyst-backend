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
            "information in hte knowledge"
        )

    context = "\n\n".join(document.page_content for document in documents)

    prompt = f"""
        You are a business knowledge assistant.
        Answer the user's question using only the provided business knowledge.
        Do not invent information.
        If the answer cannot be found in the provided context, say so.

        Business knowledge:
        {context}
        User question:
        {question}   
"""
    response = model.invoke(prompt)

    return response.content
