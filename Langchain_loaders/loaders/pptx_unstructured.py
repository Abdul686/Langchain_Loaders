from unstructured.partition.pptx import partition_pptx
from langchain_core.documents import Document


def load_pptx_unstructured(file_path: "D:\Desktop\Langchain_loaders\Langchain_loaders\data\pptx\FERGANA MEDICAL INSTITUTE.pptx"):
    elements = partition_pptx(filename=file_path)
    documents = []

    for el in elements:
        if el.text:
            documents.append(
                Document(
                    page_content=el.text,
                    metadata={
                        "source": file_path,
                        "type": "pptx",
                        "category": el.category,
                        "loader": "unstructured"
                    }
                )
            )

    return documents

if __name__ == "__main__":
    file_path = "D:\Desktop\Langchain_loaders\Langchain_loaders\data\pptx\FERGANA MEDICAL INSTITUTE.pptx"  # replace with your PPTX path
    docs = load_pptx_unstructured(file_path)

    print(f"Total elements extracted: {len(docs)}\n")

    for i, doc in enumerate(docs, start=1):
        print(f"Element {i}")
        print(f"Metadata: {doc.metadata}")
        print(f"Content:\n{doc.page_content}")
        print("-" * 80)

