# import pdfplumber
# from typing import List, Dict


# def extract_pdf_everything(pdf_path: str) -> List[Dict]:
#     """
#     Extract EVERYTHING from PDF without filtering.
#     No page is skipped.
#     """
#     results = []

#     with pdfplumber.open(pdf_path) as pdf:
#         for page_index, page in enumerate(pdf.pages, start=1):

#             page_result = {
#                 "page": page_index,
#                 "text": None,
#                 "tables": [],
#                 "images_count": 0,
#                 "extraction_status": {
#                     "text_extracted": False,
#                     "tables_extracted": False
#                 }
#             }

#             # ---- TEXT ----
#             try:
#                 text = page.extract_text()
#                 if text:
#                     page_result["text"] = text.strip()
#                     page_result["extraction_status"]["text_extracted"] = True
#                 else:
#                     page_result["text"] = ""
#             except Exception as e:
#                 page_result["text"] = f"[TEXT EXTRACTION FAILED] {str(e)}"

#             # ---- TABLES ----
#             try:
#                 tables = page.extract_tables()
#                 page_result["tables"] = tables if tables else []
#                 page_result["extraction_status"]["tables_extracted"] = bool(tables)
#             except Exception as e:
#                 page_result["tables"] = []
#                 page_result["tables_error"] = str(e)

#             # ---- IMAGES ----
#             try:
#                 page_result["images_count"] = len(page.images)
#             except Exception:
#                 page_result["images_count"] = 0

#             results.append(page_result)

#     return results


# if __name__ == "__main__":
#     pdf_path = r"D:\Desktop\Langchain_loaders\Langchain_loaders\data\pdf\Copy of IBMMaaS360_Best_Practices_for_Policies.pdf"
#     data = extract_pdf_everything(pdf_path)

#     for page in data:
#         print("\n==============================")
#         print(f"PAGE: {page['page']}")
#         print("Text extracted:", page["extraction_status"]["text_extracted"])
#         print("Tables extracted:", page["extraction_status"]["tables_extracted"])
#         print("Images:", page["images_count"])
#         print("Text preview:", (page["text"][:300] if page["text"] else ""))

import pdfplumber
from typing import List, Dict


def extract_text_layout_aware(page) -> str:
    """
    Reconstruct text using word-level extraction.
    """
    words = page.extract_words(use_text_flow=True)

    if not words:
        return ""

    lines = {}
    for w in words:
        y = round(w["top"], 1)
        lines.setdefault(y, []).append(w)

    reconstructed_lines = []
    for y in sorted(lines.keys()):
        line_words = sorted(lines[y], key=lambda x: x["x0"])
        line_text = " ".join(w["text"] for w in line_words)
        reconstructed_lines.append(line_text)

    return "\n".join(reconstructed_lines)


def extract_pdf_everything(pdf_path: str) -> List[Dict]:
    results = []

    with pdfplumber.open(pdf_path) as pdf:
        for page_index, page in enumerate(pdf.pages, start=1):

            page_result = {
                "page": page_index,
                "text": "",
                "tables": [],
                "images_count": len(page.images),
                "status": {}
            }

            # TEXT (layout-aware)
            try:
                page_result["text"] = extract_text_layout_aware(page)
                page_result["status"]["text"] = "ok"
            except Exception as e:
                page_result["text"] = ""
                page_result["status"]["text"] = str(e)

            # TABLES
            try:
                page_result["tables"] = page.extract_tables() or []
                page_result["status"]["tables"] = "ok"
            except Exception as e:
                page_result["tables"] = []
                page_result["status"]["tables"] = str(e)

            results.append(page_result)

    return results


if __name__ == "__main__":
    pdf_path = r"D:\Desktop\Langchain_loaders\Langchain_loaders\data\pdf\Copy of IBMMaaS360_Technical_Support_Guide.pdf"
    data = extract_pdf_everything(pdf_path)

    for page in data:
        print("\n==============================")
        print(f"PAGE {page['page']}")
        print(page["text"][:800])
