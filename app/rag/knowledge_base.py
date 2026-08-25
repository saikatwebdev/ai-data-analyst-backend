from langchain_core.documents import Document

class KnowledgeBase:

    def __init__(self):
        self.documents: list[Document] = []
        self.vector_store = None
        self.retriever = None


    def add_documents(self, documents: list[Document]):
        self.documents.extend(documents)

    def set_vectore_store(self, vector_store):
        self.vector_store = vector_store

        self.retriever = vector_store.as_retriever(
            search_kwargs={
                "k":3
            }
        )

    def get_retriever(self):

        if self.retriever is None:
            raise ValueError(
                "Knowledge base has not been initialized."
            )
        return self.retriever


knowledge_base = KnowledgeBase()