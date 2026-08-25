from app.rag.loader import load_text_file
from app.rag.splitter import split_documents
from app.rag.vector_store import create_vector_store
from app.rag.knowledge_base import knowledge_base


def index_docuement(file_path:str):
    documents = load_text_file(file_path)

    chunks = split_documents(documents)
    vector_store = create_vector_store( chunks)

    knowledge_base.add_documents(chunks)

    knowledge_base.set_vectore_store(vector_store)


    return{
        "documents": len(documents),
        "chunks": len(chunks)
    }