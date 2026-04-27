"""
===========================================================
Docling Loader + Hybrid Chunking Pipeline
===========================================================

PIPELINE FLOW:
PDF → Docling → Structured JSON → Block Extraction
→ Hybrid Chunking → Embedding-ready chunks

OUTPUT FILES (new recognizable names):
docling_hybrid_output.json
docling_hybrid_output.html
docling_hybrid_chunks.json
===========================================================
"""

# =========================================================
# 1️⃣ IMPORTS
# =========================================================
import json
import re
from typing import List, Dict
from docling.document_converter import DocumentConverter


# =========================================================
# 2️⃣ CONFIG
# =========================================================
PDF_PATH = r"D:\Desktop\Langchain_loaders\Langchain_loaders\data\pdf\Copy of IBMMaaS360_Technical_Support_Guide.pdf"

# changed output filenames, clearly tied to this script name
OUTPUT_JSON = "docling_hybrid_output.json"
OUTPUT_HTML = "docling_hybrid_output.html"
OUTPUT_CHUNKS = "docling_hybrid_chunks.json"


# =========================================================
# 3️⃣ HYBRID CHUNKER CLASS
# =========================================================
class HybridChunker:
    def __init__(self, chunk_size: int = 500):
        self.chunk_size = chunk_size

    def _split_sentences(self, text: str) -> List[str]:
        # basic sentence boundary splitting
        return re.split(r'(?<=[\.\?\!])\s+', text)

    def _merge_chunks(self, pieces: List[str]) -> List[str]:
        chunks = []
        current = ""

        for piece in pieces:
            if len(current.split()) + len(piece.split()) <= self.chunk_size:
                current += " " + piece
            else:
                chunks.append(current.strip())
                current = piece

        if current:
            chunks.append(current.strip())

        return chunks

    def text_chunk(self, text: str) -> List[str]:
        sentences = self._split_sentences(text)
        return self._merge_chunks(sentences)

    def table_chunk(self, rows: List[List[str]]) -> List[str]:
        chunks = []
        current = ""

        for r in rows:
            row_text = " | ".join(r)

            if len(current.split()) + len(row_text.split()) <= self.chunk_size:
                current += "\n" + row_text
            else:
                chunks.append(current.strip())
                current = row_text

        if current:
            chunks.append(current.strip())

        return chunks

    def chunk_block(self, block: Dict) -> List[Dict]:
        """
        block: {'type': 'text'/'table'/'heading', 'data': ...}
        """
        chunks = []

        if block["type"] == "text":
            for part in self.text_chunk(block["data"]):
                chunks.append({
                    "content": part,
                    "metadata": block["metadata"]
                })

        elif block["type"] == "table":
            for part in self.table_chunk(block["data"]):
                chunks.append({
                    "content": part,
                    "metadata": block["metadata"]
                })

        else:
            chunks.append({
                "content": str(block["data"]),
                "metadata": block["metadata"]
            })

        return chunks


# =========================================================
# 4️⃣ LOAD PDF USING DOCLING
# =========================================================
print("📄 Loading PDF...")

converter = DocumentConverter()
result = converter.convert(PDF_PATH)
document = result.document

# Save structured JSON
try:
    doc_json = document.model_dump()
except AttributeError:
    doc_json = document.dict()

with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
    json.dump(doc_json, f, indent=2, ensure_ascii=False)

print(f"✅ JSON saved → {OUTPUT_JSON}")

# Save HTML for visual check
html_content = document.export_to_html()
with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"✅ HTML saved → {OUTPUT_HTML}")


# =========================================================
# 5️⃣ EXTRACT BLOCKS FROM DOCLING JSON
# =========================================================
print("🔍 Extracting blocks...")

blocks = []

# Docling JSON structure varies with versions; adaptively find content
# Here we assume content is available in texts/tables lists
# (If your Docling version differs, adjust accordingly as you did previously.)

# Extract text blocks
for t in doc_json.get("texts", []):
    text_content = t.get("text", "").strip()
    if not text_content:
        continue

    blocks.append({
        "type": "text",
        "data": text_content,
        "metadata": {
            "type": "text",
            "page": t.get("page_no")  # attempt to use available page field
        }
    })

# Extract table blocks
for table in doc_json.get("tables", []):
    rows_data = []
    for row in table.get("data", []):
        row_text = []
        for cell in row:
            if isinstance(cell, dict):
                row_text.append(cell.get("text", ""))
            else:
                row_text.append(str(cell))
        rows_data.append(row_text)

    blocks.append({
        "type": "table",
        "data": rows_data,
        "metadata": {
            "type": "table",
            "page": table.get("page_no")
        }
    })

print(f"✅ Blocks extracted: {len(blocks)}")


# =========================================================
# 6️⃣ APPLY HYBRID CHUNKING
# =========================================================
print("🧠 Running Hybrid Chunker...")

chunker = HybridChunker(chunk_size=300)
final_chunks = []

for block in blocks:
    final_chunks.extend(chunker.chunk_block(block))

print(f"✅ Total chunks created: {len(final_chunks)}")


# =========================================================
# 7️⃣ SAVE CHUNKS
# =========================================================
with open(OUTPUT_CHUNKS, "w", encoding="utf-8") as f:
    json.dump(final_chunks, f, indent=2, ensure_ascii=False)

print(f"🎉 Pipeline Complete → chunks saved to {OUTPUT_CHUNKS}")
