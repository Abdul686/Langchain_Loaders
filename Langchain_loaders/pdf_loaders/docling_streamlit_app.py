# import streamlit as st
# import os
# import json
# import tempfile

# from docling.document_converter import DocumentConverter

# # ============================================================
# # STREAMLIT CONFIG
# # ============================================================
# st.set_page_config(
#     page_title="Docling PDF Extractor",
#     layout="wide"
# )

# st.title("📄 Docling PDF Extraction (Layout Preserving)")
# st.caption("Images → Images | Tables → Tables | Flowcharts → Images | Text → Text")

# # ============================================================
# # FILE UPLOAD
# # ============================================================
# uploaded_file = st.file_uploader(
#     "Upload a PDF document",
#     type=["pdf"]
# )

# if not uploaded_file:
#     st.info("👆 Upload a PDF to begin")
#     st.stop()

# # ============================================================
# # TEMP WORKSPACE
# # ============================================================
# temp_dir = tempfile.mkdtemp()
# pdf_path = os.path.join(temp_dir, uploaded_file.name)

# with open(pdf_path, "wb") as f:
#     f.write(uploaded_file.read())

# output_dir = os.path.join(temp_dir, "docling_output")
# os.makedirs(output_dir, exist_ok=True)

# html_path = os.path.join(output_dir, "output.html")
# json_path = os.path.join(output_dir, "output.json")

# # ============================================================
# # DOC-LING CONVERSION (CORRECT API)
# # ============================================================
# st.write("🔍 Parsing document with Docling (layout-aware)...")

# converter = DocumentConverter()
# result = converter.convert(pdf_path)

# document = result.document  # ✅ correct object

# # ============================================================
# # EXPORT (NEW DOC-LING STYLE)
# # ============================================================
# html_content = document.export_to_html()
# json_content = document.export_to_json()

# # Save manually
# with open(html_path, "w", encoding="utf-8") as f:
#     f.write(html_content)

# with open(json_path, "w", encoding="utf-8") as f:
#     json.dump(json_content, f, indent=2)

# st.success("✅ Extraction complete")

# # ============================================================
# # SIDE-BY-SIDE VIEW
# # ============================================================
# col1, col2 = st.columns(2)

# with col1:
#     st.subheader("📕 Original PDF")
#     st.pdf(pdf_path)

# with col2:
#     st.subheader("📘 Extracted Output (Docling HTML)")
#     st.components.v1.html(
#         html_content,
#         height=900,
#         scrolling=True
#     )

# # ============================================================
# # JSON VIEW & DOWNLOAD
# # ============================================================
# st.subheader("📊 Structured Output (JSON – for RAG)")

# st.json(json_content, expanded=False)

# st.download_button(
#     label="⬇️ Download JSON",
#     data=json.dumps(json_content, indent=2),
#     file_name="docling_output.json",
#     mime="application/json"
# )

from docling.document_converter import DocumentConverter
import json

PDF_PATH = r"D:\Desktop\Langchain_loaders\Langchain_loaders\data\pdf\Copy of IBMMaaS360_Technical_Support_Guide.pdf"

converter = DocumentConverter()
result = converter.convert(PDF_PATH)

document = result.document

# ✅ JSON (STRUCTURED: tables, images, text, layout)
try:
    data = document.model_dump()     # Pydantic v2
except AttributeError:
    data = document.dict()           # Pydantic v1

with open("output.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

# ✅ OPTIONAL visual verification
html = document.export_to_html()
with open("output.html", "w", encoding="utf-8") as f:
    f.write(html)

print("✅ Extraction complete")
