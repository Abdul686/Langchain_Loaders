from Langchain_loaders.loaders.docx_python_docx import load_docx_python_docx
from Langchain_loaders.loaders.docx_unstructured import load_docx_unstructured
from Langchain_loaders.loaders.docx_langchain import load_docx_langchain


DOCX_PATH = "D:\Desktop\Langchain_loaders\Langchain_loaders\data\docx\Principal Component Analysis.docx"

print("\n===== python-docx =====")
docs = load_docx_python_docx(DOCX_PATH)
for d in docs:
    print(d)

print("\n===== unstructured =====")
docs = load_docx_unstructured(DOCX_PATH)
for d in docs:
    print(d)

print("\n===== langchain =====")
docs = load_docx_langchain(DOCX_PATH)
for d in docs:
    print(d.page_content)
