import pdfplumber
from typing import List, Dict


def is_table_header(row: List[str]) -> bool:
    """
    Heuristic: treat a row as header if most cells are non-numeric
    """
    if not row:
        return False
    non_numeric = sum(
        1 for cell in row if cell and not cell.replace(".", "").isdigit()
    )
    return non_numeric >= max(1, len(row) // 2)


def extract_pdf_structure(pdf_path: str) -> List[Dict]:
    """
    Extracts text and tables page by page
    Merges tables that continue across pages
    """
    structured_data = []
    active_table = None

    with pdfplumber.open(pdf_path) as pdf:
        for page_index, page in enumerate(pdf.pages, start=1):
            page_text = page.extract_text() or ""
            tables = page.extract_tables()

            page_entry = {
                "page": page_index,
                "text": page_text.strip(),
                "tables": []
            }

            for table in tables:
                if not table or not table[0]:
                    continue

                if active_table:
                    # Check if this table is continuation
                    if not is_table_header(table[0]):
                        active_table["rows"].extend(table)
                        active_table["end_page"] = page_index
                        continue
                    else:
                        structured_data.append(active_table)
                        active_table = None

                # Start new table
                active_table = {
                    "start_page": page_index,
                    "end_page": page_index,
                    "header": table[0],
                    "rows": table[1:]
                }

            if page_entry["text"]:
                page_entry["text"] = clean_repeated_headers(page_entry["text"])

            structured_data.append(page_entry)

        if active_table:
            structured_data.append(active_table)

    return structured_data


def clean_repeated_headers(text: str) -> str:
    """
    Removes obvious repeating headers/footers
    """
    lines = text.splitlines()
    cleaned = [
        line for line in lines
        if not line.strip().isdigit()
        and len(line.strip()) > 3
    ]
    return "\n".join(cleaned)


if __name__ == "__main__":
    pdf_path = "D:\Desktop\Langchain_loaders\Langchain_loaders\data\pdf\Copy of IBM_SAM_ESSO_PoliciesGuide_pdf.pdf"
    data = extract_pdf_structure(pdf_path)

    for item in data:
        print("\n---")
        for k, v in item.items():
            print(f"{k}: {str(v)[:300]}")
