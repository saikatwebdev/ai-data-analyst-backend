from app.rag.indexer import index_docuement
from app.rag.knowledge_base import knowledge_base


result = index_docuement("data/sales_policy.txt")


print(result)

retriever = knowledge_base.get_retriever()

results = retriever.invoke(
    "Waht qualifies as a high-value customer?"
)

for document in results:
    print(" \n---")
    print(
        document.page_content
    )