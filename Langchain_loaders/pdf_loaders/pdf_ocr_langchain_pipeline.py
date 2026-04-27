# import fitz  # PyMuPDF
# import easyocr
# import numpy as np
# from PIL import Image
# import json
# from typing import List, Dict

# # LangChain (LATEST, CORRECT)
# from langchain_ollama import OllamaLLM
# from langchain_core.prompts import PromptTemplate


# # ============================================================
# # CONFIG
# # ============================================================
# PDF_PATH = "D:\Desktop\Langchain_loaders\Langchain_loaders\data\pdf\Copy of IBMMaaS360_Technical_Support_Guide.pdf"     # <-- change this
# OUTPUT_JSON = "output.json"

# OLLAMA_MODEL = "gemma3:4b"         # or "llama3:latest"
# OCR_LANGS = ["en"]
# DPI = 300


# # ============================================================
# # OCR INITIALIZATION (CPU SAFE)
# # ============================================================
# reader = easyocr.Reader(OCR_LANGS, gpu=False)


# # ============================================================
# # PDF → IMAGES
# # ============================================================
# def pdf_to_images(pdf_path: str) -> List[Image.Image]:
#     doc = fitz.open(pdf_path)
#     images = []

#     for page in doc:
#         pix = page.get_pixmap(dpi=DPI)
#         img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
#         images.append(img)

#     return images


# # ============================================================
# # OCR WITH BOUNDING BOXES (NO INFORMATION LOSS)
# # ============================================================
# def ocr_page(image: Image.Image) -> List[Dict]:
#     img_np = np.array(image)
#     results = reader.readtext(img_np)

#     items = []
#     for bbox, text, conf in results:
#         xs = [p[0] for p in bbox]
#         ys = [p[1] for p in bbox]
#         items.append({
#             "text": text,
#             "confidence": float(conf),
#             "x_min": min(xs),
#             "y_min": min(ys),
#             "x_max": max(xs),
#             "y_max": max(ys),
#         })

#     return items


# # ============================================================
# # LINE RECONSTRUCTION (GEOMETRY-BASED)
# # ============================================================
# def reconstruct_lines(ocr_items: List[Dict], y_tol: int = 10) -> List[str]:
#     """
#     Groups OCR tokens into lines using Y-coordinate proximity.
#     Preserves ALL text exactly as OCR produced.
#     """
#     ocr_items = sorted(ocr_items, key=lambda x: x["y_min"])
#     lines = []

#     current_line = []
#     current_y = None

#     for item in ocr_items:
#         if current_y is None or abs(item["y_min"] - current_y) <= y_tol:
#             current_line.append(item)
#             current_y = item["y_min"]
#         else:
#             current_line = sorted(current_line, key=lambda x: x["x_min"])
#             lines.append(" | ".join(i["text"] for i in current_line))
#             current_line = [item]
#             current_y = item["y_min"]

#     if current_line:
#         current_line = sorted(current_line, key=lambda x: x["x_min"])
#         lines.append(" | ".join(i["text"] for i in current_line))

#     return lines


# # ============================================================
# # LANGCHAIN LLM (OLLAMA – CORRECT API)
# # ============================================================
# llm = OllamaLLM(
#     model=OLLAMA_MODEL,
#     temperature=0.0
# )

# prompt = PromptTemplate(
#     input_variables=["lines"],
#     template="""
# You are a DOCUMENT STRUCTURE PARSER.

# STRICT RULES (NON-NEGOTIABLE):
# - DO NOT add any new text
# - DO NOT remove any text
# - DO NOT summarize
# - DO NOT infer missing values
# - Preserve EVERY line EXACTLY
# - If structure is unclear, keep raw text

# TASK:
# 1. Detect tables and return them as rows & columns
# 2. Detect workflows / flowcharts and return ordered steps
# 3. Keep narrative text unchanged

# INPUT LINES:
# {lines}

# OUTPUT JSON ONLY (no markdown, no explanation):
# {{
#   "tables": [
#     {{
#       "columns": [],
#       "rows": []
#     }}
#   ],
#   "workflows": [
#     {{
#       "steps": []
#     }}
#   ],
#   "text": []
# }}
# """
# )


# def llm_structure_parse(lines: List[str]) -> Dict:
#     formatted_prompt = prompt.format(
#         lines=json.dumps(lines, indent=2)
#     )

#     response = llm.invoke(formatted_prompt)

#     try:
#         return json.loads(response)
#     except json.JSONDecodeError:
#         # SAFETY FALLBACK → ZERO DATA LOSS
#         return {
#             "tables": [],
#             "workflows": [],
#             "text": lines
#         }


# # ============================================================
# # FULL PIPELINE (PDF → OCR → STRUCTURE)
# # ============================================================
# def parse_scanned_pdf(pdf_path: str) -> Dict:
#     images = pdf_to_images(pdf_path)

#     final_output = {
#         "tables": [],
#         "workflows": [],
#         "text": []
#     }

#     for page_no, img in enumerate(images, start=1):
#         ocr_items = ocr_page(img)
#         lines = reconstruct_lines(ocr_items)

#         structured = llm_structure_parse(lines)

#         for table in structured.get("tables", []):
#             table["page"] = page_no
#             final_output["tables"].append(table)

#         for workflow in structured.get("workflows", []):
#             workflow["page"] = page_no
#             final_output["workflows"].append(workflow)

#         for txt in structured.get("text", []):
#             final_output["text"].append({
#                 "page": page_no,
#                 "content": txt
#             })

#     return final_output


# # ============================================================
# # RUN
# # ============================================================
# if __name__ == "__main__":
#     result = parse_scanned_pdf(PDF_PATH)

#     with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
#         json.dump(result, f, indent=2, ensure_ascii=False)

#     print("✅ PDF parsed successfully")
#     print(f"📄 Output saved to: {OUTPUT_JSON}")

import fitz  # PyMuPDF
import easyocr
import numpy as np
from PIL import Image
import json
from typing import List, Dict

from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate


# ============================================================
# CONFIG
# ============================================================
PDF_PATH = r"D:\Desktop\Langchain_loaders\Langchain_loaders\data\pdf\Copy of IBMMaaS360_Technical_Support_Guide.pdf"
OUTPUT_JSON = "output.json"

OLLAMA_MODEL = "gemma3:4b"
OCR_LANGS = ["en"]
DPI = 200                 # 🔥 Reduced DPI (major speedup)
BATCH_SIZE = 100          # 🔥 LLM batching


# ============================================================
# OCR INIT
# ============================================================
reader = easyocr.Reader(OCR_LANGS, gpu=False)


# ============================================================
# PDF → IMAGES
# ============================================================
def pdf_to_images(pdf_path: str) -> List[Image.Image]:
    doc = fitz.open(pdf_path)
    images = []

    for page in doc:
        pix = page.get_pixmap(dpi=DPI)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        images.append(img)

    return images


# ============================================================
# OCR PAGE
# ============================================================
def ocr_page(image: Image.Image) -> List[Dict]:
    img_np = np.array(image)
    results = reader.readtext(img_np, detail=1)

    items = []
    for bbox, text, conf in results:
        xs = [p[0] for p in bbox]
        ys = [p[1] for p in bbox]
        items.append({
            "text": text,
            "x_min": min(xs),
            "y_min": min(ys),
        })
    return items


# ============================================================
# LINE RECONSTRUCTION
# ============================================================
def reconstruct_lines(ocr_items: List[Dict], y_tol: int = 10) -> List[str]:
    ocr_items = sorted(ocr_items, key=lambda x: x["y_min"])
    lines, current = [], []
    current_y = None

    for item in ocr_items:
        if current_y is None or abs(item["y_min"] - current_y) <= y_tol:
            current.append(item)
            current_y = item["y_min"]
        else:
            current = sorted(current, key=lambda x: x["x_min"])
            lines.append(" | ".join(i["text"] for i in current))
            current = [item]
            current_y = item["y_min"]

    if current:
        current = sorted(current, key=lambda x: x["x_min"])
        lines.append(" | ".join(i["text"] for i in current))

    return lines


# ============================================================
# LLM SETUP
# ============================================================
llm = OllamaLLM(model=OLLAMA_MODEL, temperature=0.0)

prompt = PromptTemplate(
    input_variables=["lines"],
    template="""
Classify OCR lines conservatively.

Rules:
- DO NOT rewrite text
- DO NOT infer
- DO NOT merge lines
- Preserve everything

Return JSON only:
{{
  "tables": [],
  "workflows": [],
  "text": []
}}

OCR lines:
{lines}
"""
)



def llm_structure_parse(lines: List[str]) -> Dict:
    formatted = prompt.format(lines=json.dumps(lines, indent=2))
    response = llm.invoke(formatted)

    try:
        return json.loads(response)
    except json.JSONDecodeError:
        return {"tables": [], "workflows": [], "text": lines}


# ============================================================
# BATCHING (CRITICAL)
# ============================================================
def batch_lines(lines, size=BATCH_SIZE):
    for i in range(0, len(lines), size):
        yield lines[i:i + size]


# ============================================================
# PIPELINE
# ============================================================
def parse_scanned_pdf(pdf_path: str) -> Dict:
    images = pdf_to_images(pdf_path)
    print(f"📄 Pages detected: {len(images)}")

    output = {"tables": [], "workflows": [], "text": []}

    for page_no, img in enumerate(images, 1):
        print(f"\n🔍 OCR page {page_no}")
        ocr_items = ocr_page(img)
        lines = reconstruct_lines(ocr_items)
        print(f"🧱 Lines extracted: {len(lines)}")

        for batch_no, batch in enumerate(batch_lines(lines), 1):
            print(f"🧠 LLM batch {batch_no} (page {page_no})")
            structured = llm_structure_parse(batch)

            for txt in structured.get("text", batch):
                output["text"].append({
                    "page": page_no,
                    "content": txt
                })

    return output


# ============================================================
# RUN SAFE
# ============================================================
if __name__ == "__main__":
    try:
        result = parse_scanned_pdf(PDF_PATH)
        with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print("\n✅ Done. Output saved.")
    except KeyboardInterrupt:
        print("\n⛔ Interrupted by user. Exiting safely.")
