from langchain_community.document_loaders import UnstructuredWordDocumentLoader

def load_docx_langchain(file_path:"D:\Desktop\Langchain_loaders\Langchain_loaders\data\docx\Principal Component Analysis.docx"):
    loader = UnstructuredWordDocumentLoader(file_path)
    docs = loader.load()

    return docs

if __name__ == "__main__":
    DOCX_PATH = "D:\Desktop\Langchain_loaders\Langchain_loaders\data\docx\Principal Component Analysis.docx"  # change path if needed

    docs = load_docx_langchain(DOCX_PATH)

    print("\n========== DOCX (LANGCHAIN) EXTRACTION RESULT ==========\n")

    for idx, doc in enumerate(docs, start=1):
        print(f"----- Item {idx} -----")
        print("Source   :", doc.metadata.get("source", "N/A"))
        print("Metadata :", doc.metadata)
        print("Content  :")
        print(doc.page_content)
        print()

    print("========== END ==========\n")
