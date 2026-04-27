from langchain_community.document_loaders import UnstructuredPowerPointLoader


def load_pptx_langchain(file_path:"D:\Desktop\Langchain_loaders\Langchain_loaders\data\pptx\FERGANA MEDICAL INSTITUTE.pptx"):
    loader = UnstructuredPowerPointLoader(file_path)
    documents = loader.load()

    for doc in documents:
        doc.metadata["type"] = "pptx"
        doc.metadata["loader"] = "langchain-unstructured"

    return documents

if __name__ == "__main__":
    file_path = "D:\Desktop\Langchain_loaders\Langchain_loaders\data\pptx\FERGANA MEDICAL INSTITUTE.pptx"  # Make sure this file exists
    docs = load_pptx_langchain(file_path)

    print(f"Total elements extracted: {len(docs)}\n")

    for i, doc in enumerate(docs, start=1):
        print(f"Element {i}")
        print(f"Metadata: {doc.metadata}")
        print(f"Content:\n{doc.page_content}\n")
        print("-" * 80)
