# step03/load_docx.py — 2장: 워드(DOCX) 파일 읽기
from app.rag.doc_loader import DOCXLoader

docs = DOCXLoader("data/docs/amuguna.docx").load()

print("Document 개수:", len(docs))
print("메타데이터:", docs[0].metadata)
print("\n내용:\n", docs[0].page_content)
