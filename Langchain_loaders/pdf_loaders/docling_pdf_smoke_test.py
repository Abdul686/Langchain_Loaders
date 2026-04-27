# from docling.document_converter import DocumentConverter

# PDF_PATH = r"D:\Desktop\Langchain_loaders\Langchain_loaders\data\pdf\01_ml-overview_notes.pdf"


# def safe_doc_to_dict(doc):
#     if hasattr(doc, "model_dump"):      # Pydantic v2
#         return doc.model_dump()
#     elif hasattr(doc, "dict"):          # Pydantic v1
#         return doc.dict()
#     else:
#         return dict(doc)


# def test_docling_pdf(pdf_path: str):
#     print("Starting Docling PDF test...")

#     converter = DocumentConverter()
#     result = converter.convert(source=pdf_path)

#     doc = result.document
#     print("Conversion successful!")
#     print("Document type:", type(doc))

#     doc_dict = safe_doc_to_dict(doc)

#     pages = doc_dict.get("pages", {})
#     print("Total pages:", len(pages))

#     total_items = 0
#     for page_no, page in pages.items():
#         items = page.get("items", [])
#         total_items += len(items)

#     print("Total layout items:", total_items)

#     # ---- Print first few text blocks ----
#     printed = 0
#     MAX_PRINT = 5

#     for page_no, page in pages.items():
#         for item in page.get("items", []):
#             if item.get("type") == "text" and item.get("text", "").strip():
#                 print("\n--- TEXT ITEM ---")
#                 print("Page:", page_no)
#                 print(item["text"][:300])
#                 printed += 1
#                 if printed >= MAX_PRINT:
#                     return


# if __name__ == "__main__":
#     test_docling_pdf(PDF_PATH)


# from docling.document_converter import DocumentConverter

# PDF_PATH = r"D:\Desktop\Langchain_loaders\Langchain_loaders\data\pdf\01_ml-overview_notes.pdf"

# def inspect_docling_output(pdf_path: str):
#     print("Starting Docling inspection...")

#     converter = DocumentConverter()
#     result = converter.convert(source=pdf_path)

#     doc = result.document
#     print("Conversion successful!")
#     print("Document type:", type(doc))

#     # ✅ Export as Markdown (BEST way to debug)
#     md_text = doc.export_to_markdown()

#     print("\n===== MARKDOWN PREVIEW (first 1500 chars) =====\n")
#     print(md_text[:1500])

#     # Optional: save to file for inspection
#     output_md = "docling_output_preview.md"
#     with open(output_md, "w", encoding="utf-8") as f:
#         f.write(md_text)

#     print(f"\nFull extracted content saved to: {output_md}")

# if __name__ == "__main__":
#     inspect_docling_output(PDF_PATH)

from docling.document_converter import DocumentConverter
from pathlib import Path

PDF_PATH = r"D:\Desktop\Langchain_loaders\Langchain_loaders\data\pdf\01_ml-overview_notes.pdf"
OUTPUT_MD = "docling_full_output.md"

def extract_full_content(pdf_path: str):
    print("Starting full Docling extraction...")

    converter = DocumentConverter()
    result = converter.convert(source=pdf_path)

    doc = result.document
    print("Conversion successful!")
    print("Document type:", type(doc))

    # 🔑 Export EVERYTHING to Markdown
    markdown_text = doc.export_to_markdown()

    Path(OUTPUT_MD).write_text(markdown_text, encoding="utf-8")

    print(f"\n✅ Full extracted content saved to: {OUTPUT_MD}")
    print(f"Characters extracted: {len(markdown_text)}")

if __name__ == "__main__":
    extract_full_content(PDF_PATH)
