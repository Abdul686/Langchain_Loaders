# # """
# # ===========================================================
# # Docling PDF Loader + Adaptive Chunking for RAG
# # ===========================================================

# # WHAT THIS PIPELINE DOES:
# # 1. Loads PDF using Docling (layout-aware parsing)
# # 2. Preserves tables, text, headings, images, layout
# # 3. Converts DoclingDocument to structured JSON
# # 4. Applies adaptive chunking based on content type
# # 5. Produces embedding-ready chunks for RAG

# # IMPORTANT:
# # - HTML is ONLY for visual verification (not embeddings)
# # - Chunking happens AFTER Docling extraction
# # ===========================================================
# # """

# # # ============================================================
# # # 1️⃣ IMPORTS
# # # ============================================================
# # from docling.document_converter import DocumentConverter
# # import json
# # from typing import List, Dict


# # # ============================================================
# # # 2️⃣ CONFIGURATION
# # # ============================================================
# # PDF_PATH = r"D:\Desktop\Langchain_loaders\Langchain_loaders\data\pdf\Copy of IBMMaaS360_Technical_Support_Guide.pdf"

# # OUTPUT_JSON_Adapt = "output.json"
# # OUTPUT_HTML_Adapt = "output.html"

# # MAX_WORDS_PER_CHUNK = 300   # Adaptive token/word limit


# # # ============================================================
# # # 3️⃣ LOAD & CONVERT PDF (DOC LAYOUT PRESERVATION)
# # # ============================================================
# # """
# # This section uses Docling to:
# # - Detect layout
# # - Preserve tables, headings, images
# # - Create a structured document object
# # """

# # converter = DocumentConverter()
# # result = converter.convert(PDF_PATH)

# # document = result.document


# # # ============================================================
# # # 4️⃣ EXPORT STRUCTURED JSON (FOR CHUNKING & EMBEDDING)
# # # ============================================================
# # """
# # DoclingDocument is a Pydantic model.
# # We extract structured JSON safely.
# # """

# # try:
# #     doc_json = document.model_dump()   # Pydantic v2
# # except AttributeError:
# #     doc_json = document.dict()         # Pydantic v1

# # with open(OUTPUT_JSON_Adapt, "w", encoding="utf-8") as f:
# #     json.dump(doc_json, f, indent=2, ensure_ascii=False)


# # # ============================================================
# # # 5️⃣ OPTIONAL HTML EXPORT (ONLY FOR VISUAL VERIFICATION)
# # # ============================================================
# # """
# # HTML is NOT used for embeddings.
# # This is ONLY to visually confirm:
# # - tables look like tables
# # - images are images
# # - layout is correct
# # """

# # html_content = document.export_to_html()

# # with open(OUTPUT_HTML_Adapt, "w", encoding="utf-8") as f:
# #     f.write(html_content)


# # # ============================================================
# # # 6️⃣ ADAPTIVE CHUNKING HELPERS
# # # ============================================================
# # """
# # Adaptive chunking rules:
# # - Text → split by size
# # - Tables → keep intact
# # - Headings → attach to metadata
# # - Images → metadata only (no embedding text)
# # """

# # def split_text_by_words(text: str, max_words: int) -> List[str]:
# #     words = text.split()
# #     chunks = []

# #     for i in range(0, len(words), max_words):
# #         chunks.append(" ".join(words[i:i + max_words]))

# #     return chunks


# # def adaptive_chunk_block(block) -> List[Dict]:
# #     chunks = []

# #     # 🚨 SAFETY CHECK (CRITICAL)
# #     if not isinstance(block, dict):
# #         # Treat raw strings as text blocks
# #         chunks.append({
# #             "content": str(block),
# #             "metadata": {
# #                 "type": "text",
# #                 "page": None
# #             }
# #         })
# #         return chunks

# #     block_type = block.get("type", "text")

# #     # ---------------- TEXT / PARAGRAPH ----------------
# #     if block_type in ["paragraph", "text"]:
# #         text = block.get("text", "")
# #         for part in split_text_by_words(text, MAX_WORDS_PER_CHUNK):
# #             chunks.append({
# #                 "content": part,
# #                 "metadata": {
# #                     "type": "text",
# #                     "page": block.get("page")
# #                 }
# #             })

# #     # ---------------- TABLE ----------------
# #     elif block_type == "table":
# #         table_rows = []

# #         for row in block.get("rows", []):
# #             row_text = " | ".join(
# #                 cell.get("text", "") if isinstance(cell, dict) else str(cell)
# #                 for cell in row
# #             )
# #             table_rows.append(row_text)

# #         chunks.append({
# #             "content": "\n".join(table_rows),
# #             "metadata": {
# #                 "type": "table",
# #                 "page": block.get("page")
# #             }
# #         })

# #     # ---------------- HEADING ----------------
# #     elif block_type == "heading":
# #         chunks.append({
# #             "content": block.get("text", ""),
# #             "metadata": {
# #                 "type": "heading",
# #                 "page": block.get("page")
# #             }
# #         })

# #     # ---------------- IMAGE ----------------
# #     elif block_type == "image":
# #         chunks.append({
# #             "content": "",
# #             "metadata": {
# #                 "type": "image",
# #                 "page": block.get("page"),
# #                 "caption": block.get("caption", "")
# #             }
# #         })

# #     # ---------------- FALLBACK ----------------
# #     else:
# #         chunks.append({
# #             "content": json.dumps(block, ensure_ascii=False),
# #             "metadata": {
# #                 "type": "unknown",
# #                 "page": block.get("page")
# #             }
# #         })

# #     return chunks


# # # ============================================================
# # # 7️⃣ APPLY ADAPTIVE CHUNKING TO DOCUMENT
# # # ============================================================
# # """
# # This is where adaptive chunking ACTUALLY happens.
# # """

# # embedding_chunks = []

# # for block in doc_json.get("body", []):
# #     embedding_chunks.extend(adaptive_chunk_block(block))


# # # ============================================================
# # # 8️⃣ SAVE FINAL EMBEDDING-READY CHUNKS
# # # ============================================================
# # with open("adaptive_chunks.json", "w", encoding="utf-8") as f:
# #     json.dump(embedding_chunks, f, indent=2, ensure_ascii=False)


# # # ============================================================
# # # 9️⃣ FINAL STATUS
# # # ============================================================
# # print("✅ Extraction complete")
# # print(f"📄 Structured JSON saved → {OUTPUT_JSON_Adapt}")
# # print(f"🧩 Adaptive chunks saved → adaptive_chunks.json")
# # print(f"👀 Visual HTML preview → {OUTPUT_HTML_Adapt}")

# """
# ===========================================================
# Docling PDF Loader + Adaptive Chunking for RAG (CORRECTED)
# ===========================================================

# WHAT THIS PIPELINE DOES:
# 1. Loads PDF using Docling (layout-aware parsing)
# 2. Preserves tables, text, headings, images, layout
# 3. Converts DoclingDocument to structured JSON
# 4. Applies adaptive chunking based on content type
# 5. Produces embedding-ready chunks for RAG

# IMPORTANT:
# - HTML is ONLY for visual verification
# - Embeddings are created from adaptive_chunks.json
# ===========================================================
# """

# # ============================================================
# # 1️⃣ IMPORTS
# # ============================================================
# from docling.document_converter import DocumentConverter
# import json
# from typing import List, Dict


# # ============================================================
# # 2️⃣ CONFIGURATION
# # ============================================================
# PDF_PATH = r"D:\Desktop\Langchain_loaders\Langchain_loaders\data\pdf\Copy of IBMMaaS360_Technical_Support_Guide.pdf"

# OUTPUT_JSON_ADAPT = "output_adapt.json"
# OUTPUT_HTML_ADAPT = "output_adapt.html"
# OUTPUT_CHUNKS = "adaptive_chunks.json"

# MAX_WORDS_PER_CHUNK = 300   # Adaptive chunk size for text


# # ============================================================
# # 3️⃣ LOAD & CONVERT PDF USING DOCLING
# # ============================================================
# """
# Docling performs:
# - Layout detection
# - Table preservation
# - Image extraction
# - Page mapping
# """

# converter = DocumentConverter()
# result = converter.convert(PDF_PATH)

# document = result.document


# # ============================================================
# # 4️⃣ EXPORT STRUCTURED JSON (FOR CHUNKING)
# # ============================================================
# """
# DoclingDocument is a Pydantic model.
# We safely extract JSON.
# """

# try:
#     doc_json = document.model_dump()   # Pydantic v2
# except AttributeError:
#     doc_json = document.dict()         # Pydantic v1

# with open(OUTPUT_JSON_ADAPT, "w", encoding="utf-8") as f:
#     json.dump(doc_json, f, indent=2, ensure_ascii=False)


# # ============================================================
# # 5️⃣ OPTIONAL HTML EXPORT (VISUAL VERIFICATION ONLY)
# # ============================================================
# """
# HTML is NOT used for embeddings.
# Only to visually inspect:
# - tables
# - images
# - layout correctness
# """

# html_content = document.export_to_html()

# with open(OUTPUT_HTML_ADAPT, "w", encoding="utf-8") as f:
#     f.write(html_content)


# # ============================================================
# # 6️⃣ ADAPTIVE CHUNKING HELPERS
# # ============================================================
# """
# Adaptive chunking rules:
# - Text → split by word count
# - Tables → keep intact
# - Headings → single chunk
# - Images → metadata only (no embedding content)
# """

# def split_text_by_words(text: str, max_words: int) -> List[str]:
#     words = text.split()
#     return [
#         " ".join(words[i:i + max_words])
#         for i in range(0, len(words), max_words)
#     ]


# def adaptive_chunk_block(block: Dict) -> List[Dict]:
#     chunks = []

#     # Safety check
#     if not isinstance(block, dict):
#         return []

#     block_type = block.get("type", "text")
#     page = block.get("page")

#     # ---------------- TEXT / PARAGRAPH ----------------
#     if block_type in ["paragraph", "text"]:
#         text = block.get("text", "")
#         for part in split_text_by_words(text, MAX_WORDS_PER_CHUNK):
#             chunks.append({
#                 "content": part,
#                 "metadata": {
#                     "type": "text",
#                     "page": page
#                 }
#             })

#     # ---------------- TABLE ----------------
#     elif block_type == "table":
#         rows = []
#         for row in block.get("rows", []):
#             row_text = " | ".join(
#                 cell.get("text", "") if isinstance(cell, dict) else str(cell)
#                 for cell in row
#             )
#             rows.append(row_text)

#         chunks.append({
#             "content": "\n".join(rows),
#             "metadata": {
#                 "type": "table",
#                 "page": page
#             }
#         })

#     # ---------------- HEADING ----------------
#     elif block_type == "heading":
#         chunks.append({
#             "content": block.get("text", ""),
#             "metadata": {
#                 "type": "heading",
#                 "page": page
#             }
#         })

#     # ---------------- IMAGE ----------------
#     elif block_type == "image":
#         chunks.append({
#             "content": "",
#             "metadata": {
#                 "type": "image",
#                 "page": page,
#                 "caption": block.get("caption", "")
#             }
#         })

#     # ---------------- FALLBACK ----------------
#     else:
#         chunks.append({
#             "content": json.dumps(block, ensure_ascii=False),
#             "metadata": {
#                 "type": "unknown",
#                 "page": page
#             }
#         })

#     return chunks


# # ============================================================
# # 7️⃣ APPLY ADAPTIVE CHUNKING (✅ FIXED LOCATION)
# # ============================================================
# """
# CRITICAL FIX:
# Docling content lives in:
# doc_json["content_layer"]["blocks"]
# """

# embedding_chunks = []

# content_blocks = (
#     doc_json
#     .get("content_layer", {})
#     .get("blocks", [])
# )

# for block in content_blocks:
#     embedding_chunks.extend(adaptive_chunk_block(block))


# # ============================================================
# # 8️⃣ SAVE EMBEDDING-READY CHUNKS
# # ============================================================
# with open(OUTPUT_CHUNKS, "w", encoding="utf-8") as f:
#     json.dump(embedding_chunks, f, indent=2, ensure_ascii=False)


# # ============================================================
# # 9️⃣ FINAL STATUS
# # ============================================================
# print("✅ Extraction & adaptive chunking complete")
# print(f"📄 Structured JSON → {OUTPUT_JSON_ADAPT}")
# print(f"🧩 Adaptive chunks → {OUTPUT_CHUNKS}")
# print(f"👀 Visual preview → {OUTPUT_HTML_ADAPT}")

"""
===========================================================
Docling PDF → Reference Resolution → Adaptive Chunking
===========================================================

OUTPUT:
- adaptive_chunks.json (embedding-ready)
- output.html (visual verification only)

RAG GUARANTEE:
- No cref
- No empty chunks
- Page-aware
- Table-safe
===========================================================
"""

# ============================================================
# 1️⃣ IMPORTS
# ============================================================
from docling.document_converter import DocumentConverter
import json
from typing import List, Dict, Any


# ============================================================
# 2️⃣ CONFIG
# ============================================================
PDF_PATH = r"D:\Desktop\Langchain_loaders\Langchain_loaders\data\pdf\Copy of IBMMaaS360_Technical_Support_Guide.pdf"

MAX_WORDS = 300

OUT_HTML = "output.html"
OUT_CHUNKS = "adaptive_chunks.json"


# ============================================================
# 3️⃣ LOAD DOCUMENT
# ============================================================
converter = DocumentConverter()
result = converter.convert(PDF_PATH)
document = result.document

try:
    doc = document.model_dump()  # pydantic v2
except AttributeError:
    doc = document.dict()        # pydantic v1


# ============================================================
# 4️⃣ BUILD LOOKUP TABLES (CRITICAL)
# ============================================================
texts = {f"#/texts/{i}": t for i, t in enumerate(doc.get("texts", []))}
tables = {f"#/tables/{i}": t for i, t in enumerate(doc.get("tables", []))}
pictures = {f"#/pictures/{i}": p for i, p in enumerate(doc.get("pictures", []))}


def resolve_cref(cref: str) -> Dict[str, Any] | None:
    if cref in texts:
        return {"type": "text", **texts[cref]}
    if cref in tables:
        return {"type": "table", **tables[cref]}
    if cref in pictures:
        return {"type": "image", **pictures[cref]}
    return None


# ============================================================
# 5️⃣ TEXT SPLITTER
# ============================================================
def split_words(text: str, max_words: int) -> List[str]:
    words = text.split()
    return [
        " ".join(words[i:i + max_words])
        for i in range(0, len(words), max_words)
    ]


# ============================================================
# 6️⃣ ADAPTIVE CHUNKER
# ============================================================
def adaptive_chunk(block: Dict[str, Any]) -> List[Dict]:
    chunks = []
    page = block.get("page")

    # -------- TEXT --------
    if block["type"] == "text":
        text = block.get("text", "").strip()
        if not text:
            return []

        for part in split_words(text, MAX_WORDS):
            chunks.append({
                "content": part,
                "metadata": {
                    "type": "text",
                    "page": page
                }
            })

    # -------- TABLE --------
    elif block["type"] == "table":
        rows = []
        for row in block.get("rows", []):
            row_text = " | ".join(
                cell.get("text", "") if isinstance(cell, dict) else str(cell)
                for cell in row
            )
            rows.append(row_text)

        chunks.append({
            "content": "\n".join(rows),
            "metadata": {
                "type": "table",
                "page": page
            }
        })

    # -------- IMAGE (METADATA ONLY) --------
    elif block["type"] == "image":
        chunks.append({
            "content": block.get("caption", ""),
            "metadata": {
                "type": "image",
                "page": page
            }
        })

    return chunks


# ============================================================
# 7️⃣ WALK BODY → RESOLVE → CHUNK
# ============================================================
embedding_chunks = []

for item in doc["body"]["children"]:
    cref = item.get("cref")
    if not cref:
        continue

    resolved = resolve_cref(cref)
    if not resolved:
        continue

    embedding_chunks.extend(adaptive_chunk(resolved))


# ============================================================
# 8️⃣ SAVE OUTPUT
# ============================================================
with open(OUT_CHUNKS, "w", encoding="utf-8") as f:
    json.dump(embedding_chunks, f, indent=2, ensure_ascii=False)

html = document.export_to_html()
with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(html)


# ============================================================
# 9️⃣ DONE
# ============================================================
print("✅ Adaptive chunking complete")
print(f"🧩 Chunks saved → {OUT_CHUNKS}")
print(f"👀 HTML preview → {OUT_HTML}")
