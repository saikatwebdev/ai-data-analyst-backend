from pathlib import Path
from threading import Lock

from langchain_core.documents import Document

# Business documents (policies, definitions) that the agent can search.
# Every .txt file in this folder is indexed the first time it is needed.
KNOWLEDGE_DIR = Path(__file__).resolve().parents[2] / "data"


class KnowledgeBase:

    def __init__(self):
        self.documents: list[Document] = []
        self.vector_store = None
        self.retriever = None
        self._lock = Lock()

    def add_documents(self, documents: list[Document]):
        self.documents.extend(documents)

    def set_vectore_store(self, vector_store):
        self.vector_store = vector_store

        self.retriever = vector_store.as_retriever(
            search_kwargs={
                "k": 3
            }
        )

    def get_retriever(self):

        if self.retriever is None:
            raise ValueError(
                "Knowledge base has not been initialized."
            )
        return self.retriever

    def ensure_loaded(self) -> bool:
        """Index the files in data/ once. Returns False if there are none."""
        if self.retriever is not None:
            return True

        with self._lock:
            if self.retriever is not None:
                return True

            # Imported here so the app can start without the embedding
            # model being reachable; only a search needs it.
            from app.rag.loader import load_text_file
            from app.rag.splitter import split_documents
            from app.rag.vector_store import create_vector_store

            documents = []
            for path in sorted(KNOWLEDGE_DIR.glob("*.txt")):
                documents.extend(load_text_file(str(path)))

            if not documents:
                return False

            chunks = split_documents(documents)
            self.add_documents(chunks)
            self.set_vectore_store(create_vector_store(chunks))
            return True

    def search(self, query: str) -> list[Document]:
        if not self.ensure_loaded():
            return []
        return self.get_retriever().invoke(query)


knowledge_base = KnowledgeBase()
