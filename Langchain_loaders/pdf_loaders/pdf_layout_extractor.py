import fitz  # PyMuPDF
import pandas as pd
from typing import List, Dict


def extract_pdf_with_pymupdf(pdf_path: str) -> List[Dict]:
    """
    Extract text, tables, and layout blocks using PyMuPDF (NO JAVA).
    """
    results = []

    doc = fitz.open(pdf_path)

    for page_num, page in enumerate(doc, start=1):
        page_dict = {
            "page": page_num,
            "text_blocks": [],
            "tables": [],
            "images": len(page.get_images(full=True))
        }

        # ---- TEXT BLOCKS ----
        blocks = page.get_text("blocks")
        for block in blocks:
            text = block[4].strip()
            if text:
                page_dict["text_blocks"].append(text)

        # ---- TABLES ----
        try:
            tables = page.find_tables()
            for table in tables:
                df = table.to_pandas()
                if not df.empty:
                    page_dict["tables"].append({
                        "columns": list(df.columns),
                        "rows": df
                    })
        except Exception as e:
            page_dict["tables_error"] = str(e)

        results.append(page_dict)

    return results


if __name__ == "__main__":

    PDF_PATH = r"D:\Desktop\Langchain_loaders\Langchain_loaders\data\pdf\Copy of IBMMaaS360_Technical_Support_Guide.pdf"

    data = extract_pdf_with_pymupdf(PDF_PATH)

    for page in data:
        print("\n==============================")
        print(f"PAGE: {page['page']}")
        print("Images:", page["images"])

        print("\n--- TEXT ---")
        for t in page["text_blocks"][:5]:
            print(t[:200])

        print("\n--- TABLES ---")
        for i, table in enumerate(page["tables"]):
            print(f"\nTable {i + 1}")
            print(table["rows"].head())
