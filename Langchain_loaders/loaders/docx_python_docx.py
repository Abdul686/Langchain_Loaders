from docx import Document

def load_docx_python_docx(file_path:"D:\Desktop\Langchain_loaders\Langchain_loaders\data\docx\Principal Component Analysis.docx"):
    doc = Document(file_path)

    documents = []

    for i, para in enumerate(doc.paragraphs):
        text = para.text.strip()
        if text:
            documents.append({
                "page": i,
                "content": text,
                "source": "paragraph"
            })

    # Extract tables
    for t_index, table in enumerate(doc.tables):
        for r_index, row in enumerate(table.rows):
            row_text = " | ".join(cell.text.strip() for cell in row.cells)
            if row_text.strip():
                documents.append({
                    "page": f"table_{t_index}_row_{r_index}",
                    "content": row_text,
                    "source": "table"
                })

    return documents

if __name__ == "__main__":
    DOCX_PATH = "D:\Desktop\Langchain_loaders\Langchain_loaders\data\docx\Principal Component Analysis.docx"  # change path if needed

    docs = load_docx_python_docx(DOCX_PATH)

    print("\n========== DOCX EXTRACTION RESULT ==========\n")

    for idx, d in enumerate(docs, start=1):
        print(f"----- Item {idx} -----")
        print("Source :", d["source"])
        print("Page   :", d["page"])
        print("Text   :", d["content"])
        print()

    print("========== END ==========\n")
