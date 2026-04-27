from docling.document_converter import DocumentConverter
import html

PDF_PATH = r"D:\Desktop\Langchain_loaders\Langchain_loaders\data\pdf\Copy of IBMMaaS360_Technical_Support_Guide.pdf"

# Convert PDF
converter = DocumentConverter()
result = converter.convert(PDF_PATH)
document = result.document

# Export JSON
try:
    data = document.model_dump()
except:
    data = document.dict()

print("Top-level keys:", data.keys())


# ---------------------------------------------------
# Recursive extractor
# ---------------------------------------------------

def extract_elements(obj, collected):
    """Recursively walk document tree and collect elements"""
    
    if isinstance(obj, dict):

        # Detect table
        if obj.get("type") == "table":
            grid = obj.get("data", {}).get("grid")
            if grid:
                collected.append({
                    "type": "table",
                    "grid": grid
                })

        # Detect text
        if "text" in obj and isinstance(obj["text"], str):
            text = obj["text"].strip()
            if text:
                collected.append({
                    "type": "text",
                    "text": text
                })

        # Continue recursion
        for value in obj.values():
            extract_elements(value, collected)

    elif isinstance(obj, list):
        for item in obj:
            extract_elements(item, collected)


# ---------------------------------------------------
# Extract all content
# ---------------------------------------------------

elements = []
extract_elements(data, elements)

print("Total extracted elements:", len(elements))


# ---------------------------------------------------
# Merge consecutive tables
# ---------------------------------------------------

def normalize_row(row):
    return [str(c).strip().lower() for c in row]


def remove_repeated_headers(table):
    if not table or len(table) < 2:
        return table

    header_norm = normalize_row(table[0])
    cleaned = [table[0]]

    for row in table[1:]:
        if normalize_row(row) != header_norm:
            cleaned.append(row)

    return cleaned


merged_elements = []
buffer_table = None
buffer_header = None

for el in elements:

    if el["type"] == "table":
        grid = el["grid"]
        header_norm = normalize_row(grid[0])

        if buffer_table is None:
            buffer_table = grid
            buffer_header = header_norm
        elif header_norm == buffer_header:
            buffer_table.extend(grid[1:])
        else:
            merged_elements.append({
                "type": "table",
                "grid": remove_repeated_headers(buffer_table)
            })
            buffer_table = grid
            buffer_header = header_norm

    else:
        if buffer_table:
            merged_elements.append({
                "type": "table",
                "grid": remove_repeated_headers(buffer_table)
            })
            buffer_table = None
            buffer_header = None

        merged_elements.append(el)

if buffer_table:
    merged_elements.append({
        "type": "table",
        "grid": remove_repeated_headers(buffer_table)
    })


# ---------------------------------------------------
# Generate HTML
# ---------------------------------------------------

html_parts = []
html_parts.append("<html><head><meta charset='utf-8'><title>Extracted Document</title></head><body>")
html_parts.append("<h1>Extracted Document Content</h1>")

for el in merged_elements:

    if el["type"] == "text":
        html_parts.append(f"<p>{html.escape(el['text'])}</p>")

    elif el["type"] == "table":
        table = el["grid"]

        html_parts.append("<table border='1' cellspacing='0' cellpadding='6'>")

        html_parts.append("<tr>")
        for cell in table[0]:
            html_parts.append(f"<th>{html.escape(str(cell))}</th>")
        html_parts.append("</tr>")

        for row in table[1:]:
            html_parts.append("<tr>")
            for cell in row:
                html_parts.append(f"<td>{html.escape(str(cell))}</td>")
            html_parts.append("</tr>")

        html_parts.append("</table><br>")


html_parts.append("</body></html>")

with open("tabular_output.html", "w", encoding="utf-8") as f:
    f.write("\n".join(html_parts))

print("HTML file generated: tabular_output.html")
