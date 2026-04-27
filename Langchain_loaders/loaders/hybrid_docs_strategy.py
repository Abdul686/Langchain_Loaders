"""
DOCX Hybrid Enterprise Loader
Steps:
1. Lossless Extraction (python-docx)
2. Structural Normalization
3. Semantic Enrichment (unstructured)

NO CHUNKING INCLUDED (as requested)
"""

from docx import Document
from unstructured.partition.text import partition_text


# =========================================================
# STEP 1 — LOSSLESS EXTRACTION (SOURCE OF TRUTH)
# =========================================================

def extract_docx_raw(file_path: str):
    """
    Extract EVERYTHING from DOCX without semantics or filtering
    """
    doc = Document(file_path)
    blocks = []

    # ---- Paragraphs ----
    for i, para in enumerate(doc.paragraphs):
        text = para.text.strip()
        if text:
            blocks.append({
                "block_id": f"p_{i}",
                "type": "paragraph",
                "text": text
            })

    # ---- Tables ----
    for t_i, table in enumerate(doc.tables):
        for r_i, row in enumerate(table.rows):
            row_text = " | ".join(cell.text.strip() for cell in row.cells)
            if row_text:
                blocks.append({
                    "block_id": f"t_{t_i}_r_{r_i}",
                    "type": "table_row",
                    "text": row_text
                })

    return blocks


# =========================================================
# STEP 2 — STRUCTURAL NORMALIZATION (YOU CONTROL THIS)
# =========================================================

def normalize_structure(blocks):
    """
    Attach lightweight structure (sections/headings)
    WITHOUT guessing semantics
    """
    normalized = []
    current_section = None

    for block in blocks:
        text = block["text"]

        # Simple heading heuristic (SAFE & deterministic)
        if text.isupper() or text.endswith(":"):
            current_section = text
            continue

        normalized.append({
            "block_id": block["block_id"],
            "section": current_section,
            "type": block["type"],
            "content": text
        })

    return normalized


# =========================================================
# STEP 3 — SEMANTIC ENRICHMENT (OPTIONAL, NON-DESTRUCTIVE)
# =========================================================

def enrich_semantics(normalized_blocks):
    """
    Adds semantic category WITHOUT modifying content
    """
    enriched = []

    for block in normalized_blocks:
        try:
            elements = partition_text(block["content"])

            semantic_type = (
                elements[0].category
                if elements and hasattr(elements[0], "category")
                else "Unknown"
            )
        except Exception:
            semantic_type = "SemanticError"

        enriched.append({
            **block,
            "semantic_type": semantic_type
        })

    return enriched


# =========================================================
# DRIVER CODE — VIEW OUTPUT
# =========================================================

if __name__ == "__main__":

    DOCX_PATH = r"D:\Desktop\Langchain_loaders\Langchain_loaders\data\docx\Principal Component Analysis.docx"

    print("\n=== STEP 1: RAW EXTRACTION ===")
    raw_blocks = extract_docx_raw(DOCX_PATH)
    for i, b in enumerate(raw_blocks[:5], 1):
        print(f"{i}.", b)

    print("\n=== STEP 2: NORMALIZED STRUCTURE ===")
    structured_blocks = normalize_structure(raw_blocks)
    for i, b in enumerate(structured_blocks[:5], 1):
        print(f"{i}.", b)

    print("\n=== STEP 3: SEMANTIC ENRICHMENT ===")
    enriched_blocks = enrich_semantics(structured_blocks)
    for i, b in enumerate(enriched_blocks[:5], 1):
        print(f"{i}.", b)

    print(f"\nTOTAL BLOCKS PROCESSED: {len(enriched_blocks)}")
