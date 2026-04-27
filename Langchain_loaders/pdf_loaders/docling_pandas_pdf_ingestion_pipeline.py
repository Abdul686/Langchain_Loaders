"""
File: docling_pandas_pdf_ingestion_pipeline.py

Purpose:
- Enterprise-grade PDF ingestion for RAG
- Uses Docling for layout-aware extraction
- Uses Pandas for table normalization & merging
- No Java, no Tabula, no heuristic table guessing
"""

from docling.document_converter import DocumentConverter
import pandas as pd
from typing import Dict, List


# -----------------------------
# CONFIGURATION
# -----------------------------
PDF_PATH = r"D:\Desktop\Langchain_loaders\Langchain_loaders\data\pdf\Copy of IBMMaaS360_Technical_Support_Guide.pdf"


# -----------------------------
# HELPER FUNCTIONS
# -----------------------------
def normalize_headers(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize column names"""
    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace("\n", " ")
        .str.replace(" ", "_")
    )
    return df


def extract_tables_to_dataframes(doc) -> List[Dict]:
    """Convert Docling tables into Pandas DataFrames"""
    tables = []

    for table in doc.tables:
        rows = []

        for row in table.rows:
            rows.append([cell.text.strip() for cell in row.cells])

        if not rows or len(rows) < 2:
            continue

        df = pd.DataFrame(rows)

        # Promote first row to header
        df.columns = df.iloc[0]
        df = df[1:].reset_index(drop=True)

        df = normalize_headers(df)
        df = df.dropna(how="all")

        tables.append({
            "page": table.page_number,
            "schema": tuple(df.columns),
            "dataframe": df
        })

    return tables


def merge_continued_tables(tables: List[Dict]) -> Dict:
    """Merge tables with identical schemas (continued tables)"""
    merged = {}

    for table in tables:
        schema = table["schema"]
        df = table["dataframe"]

        if schema in merged:
            merged[schema] = pd.concat(
                [merged[schema], df],
                ignore_index=True
            )
        else:
            merged[schema] = df

    return merged


def extract_text_blocks(doc) -> List[Dict]:
    """Extract structured text blocks with page numbers"""
    text_blocks = []

    for block in doc.texts:
        text = block.text.strip()
        if text:
            text_blocks.append({
                "page": block.page_number,
                "text": text
            })

    return text_blocks


# -----------------------------
# MAIN PIPELINE
# -----------------------------
def run_pdf_ingestion_pipeline(pdf_path: str):
    print("\n🔹 Starting Docling PDF Ingestion Pipeline...")

    converter = DocumentConverter()
    result = converter.convert(source=pdf_path)
    document = result.document

    # ---- TEXT ----
    text_blocks = extract_text_blocks(document)
    print(f"✅ Extracted {len(text_blocks)} text blocks")

    # ---- TABLES ----
    raw_tables = extract_tables_to_dataframes(document)
    print(f"✅ Extracted {len(raw_tables)} raw tables")

    merged_tables = merge_continued_tables(raw_tables)
    print(f"✅ Merged into {len(merged_tables)} logical tables")

    # ---- PREVIEW OUTPUT ----
    print("\n================ TEXT SAMPLE ================")
    for tb in text_blocks[:3]:
        print(f"\nPage {tb['page']}:")
        print(tb["text"][:400])

    print("\n================ TABLE SAMPLE ================")
    for i, (schema, df) in enumerate(merged_tables.items()):
        print(f"\nTable {i + 1} | Columns: {schema}")
        print(df.head())
        break

    return {
        "text_blocks": text_blocks,
        "tables": merged_tables
    }


# -----------------------------
# ENTRY POINT
# -----------------------------
if __name__ == "__main__":
    run_pdf_ingestion_pipeline("D:\Desktop\Langchain_loaders\Langchain_loaders\data\pdf\Copy of IBMMaaS360_Technical_Support_Guide.pdf")
