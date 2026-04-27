from unstructured.partition.docx import partition_docx

def load_docx_unstructured(file_path:"D:\Desktop\Langchain_loaders\Langchain_loaders\data\docx\Principal Component Analysis.docx"):
    elements = partition_docx(filename=file_path)

    documents = []

    for el in elements:
        if el.text:
            documents.append({
                "content": el.text,
                "type": el.category,
                "source": "unstructured"
            })

    return documents

if __name__ == "__main__":
    DOCX_PATH = "Langchain_loaders/data/docx/Principal Component Analysis.docx"  # change path if needed

    docs = load_docx_unstructured(DOCX_PATH)

    print("\n========== DOCX (UNSTRUCTURED) EXTRACTION RESULT ==========\n")

    for idx, d in enumerate(docs, start=1):
        print(f"----- Item {idx} -----")
        print("Type   :", d["type"])
        print("Source :", d["source"])
        print("Text   :", d["content"])
        print()

    print("========== END ==========\n")
