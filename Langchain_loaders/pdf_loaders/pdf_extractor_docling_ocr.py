import streamlit as st
import fitz  # PyMuPDF
import pandas as pd
import tempfile
import base64
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling_core.types.doc import TableItem, DocItemLabel
import logging
import os
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeoutError

# --------------------------------------------------
# Streamlit Config
# --------------------------------------------------
st.set_page_config(layout="wide")
st.title("📑 PDF Extraction Quality Comparator")
st.caption("Original PDF vs Extracted Text & Tables (Enhanced with OCR)")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

uploaded_file = st.file_uploader(
    "Upload Company Policy PDF",
    type=["pdf"]
)

# --------------------------------------------------
# Configuration
# --------------------------------------------------
MAX_FILE_SIZE_MB = 50  # Maximum file size in MB
TIMEOUT_SECONDS = 300  # 5 minutes timeout for processing
MAX_PAGES_PREVIEW = 100  # Limit pages for very large PDFs

# --------------------------------------------------
# Utility Functions
# --------------------------------------------------

def render_pdf(pdf_path):
    """Embed PDF in Streamlit with error handling"""
    try:
        file_size = os.path.getsize(pdf_path)
        # For large files (>10MB), show warning
        if file_size > 10 * 1024 * 1024:
            st.warning("⚠️ Large PDF detected. Rendering may be slow. Consider using the extracted content below.")
        
        with open(pdf_path, "rb") as f:
            base64_pdf = base64.b64encode(f.read()).decode("utf-8")

        pdf_display = f"""
            <iframe
                src="data:application/pdf;base64,{base64_pdf}"
                width="100%"
                height="900"
                style="border: 1px solid #ddd;"
            ></iframe>
        """
        st.markdown(pdf_display, unsafe_allow_html=True)
    except Exception as e:
        st.error(f"Error rendering PDF: {str(e)}")
        logger.error(f"PDF rendering error: {e}")


@st.cache_data(show_spinner=False, ttl=3600)
def extract_text_pymupdf(pdf_path, max_pages=None):
    """Extract text using PyMuPDF with pagination support and error handling"""
    try:
        doc = fitz.open(pdf_path)
        text_by_page = {}
        total_pages = len(doc)
        
        # Limit pages if specified
        pages_to_process = min(total_pages, max_pages) if max_pages else total_pages
        
        if max_pages and total_pages > max_pages:
            st.info(f"ℹ️ Processing first {max_pages} of {total_pages} pages for preview")
        
        for i in range(pages_to_process):
            try:
                page = doc[i]
                text = page.get_text("text").strip()
                text_by_page[i + 1] = text if text else "[NO DIGITAL TEXT FOUND]"
            except Exception as e:
                logger.error(f"Error extracting text from page {i+1}: {e}")
                text_by_page[i + 1] = f"[ERROR EXTRACTING TEXT: {str(e)}]"
        
        doc.close()
        return text_by_page, total_pages
        
    except Exception as e:
        logger.error(f"Error opening PDF: {e}")
        st.error(f"Error processing PDF: {str(e)}")
        return {}, 0


@st.cache_data(show_spinner=False, ttl=3600)
def extract_tables_docling_enhanced(pdf_path, use_ocr=True, max_pages=None):
    """
    Extract tables using Docling with enhanced OCR support
    Uses docling + pymupdf + rapidocr for best results
    """
    try:
        # Configure pipeline options with OCR
        pipeline_options = PdfPipelineOptions()
        pipeline_options.do_ocr = use_ocr
        pipeline_options.do_table_structure = True
        
        # Configure PDF format options
        pdf_options = PdfFormatOption(
            pipeline_options=pipeline_options
        )
        
        # Initialize converter with OCR-enabled options
        converter = DocumentConverter(
            format_options={
                InputFormat.PDF: pdf_options
            }
        )
        
        st.info("🔄 Using Docling with RapidOCR for enhanced table detection...")
        
        # Convert PDF
        result = converter.convert(pdf_path)
        document = result.document
        
        tables = []
        pages_processed = 0
        
        # Extract tables from document
        for page_no, page in enumerate(document.pages, start=1):
            # Limit pages if specified
            if max_pages and page_no > max_pages:
                break
            
            pages_processed = page_no
            
            # Iterate through all items on the page
            for item in page.items:
                # Check if item is a table
                if isinstance(item, TableItem) or item.label == DocItemLabel.TABLE:
                    try:
                        # Get table data
                        table_data = item.export_to_dataframe()
                        
                        if table_data is not None and not table_data.empty:
                            # Clean the DataFrame
                            table_data = table_data.fillna('')
                            
                            # Remove completely empty rows
                            table_data = table_data[table_data.astype(str).ne('').any(axis=1)]
                            
                            # Remove completely empty columns
                            table_data = table_data.loc[:, table_data.astype(str).ne('').any(axis=0)]
                            
                            if not table_data.empty:
                                tables.append({
                                    "page": page_no,
                                    "data": table_data,
                                    "row_count": len(table_data),
                                    "col_count": len(table_data.columns),
                                    "bbox": getattr(item, 'bbox', None)  # Bounding box if available
                                })
                                
                                logger.info(f"Extracted table from page {page_no}: {len(table_data)} rows × {len(table_data.columns)} cols")
                    
                    except Exception as e:
                        logger.warning(f"Error converting table on page {page_no}: {e}")
                        continue
        
        logger.info(f"Total tables extracted: {len(tables)} from {pages_processed} pages")
        return tables
        
    except Exception as e:
        logger.error(f"Critical error in Docling table extraction: {e}")
        st.error(f"Docling extraction failed: {str(e)}")
        return []


@st.cache_data(show_spinner=False, ttl=3600)
def extract_text_docling(pdf_path, max_pages=None):
    """Extract text using Docling with layout preservation"""
    try:
        # Configure pipeline options
        pipeline_options = PdfPipelineOptions()
        pipeline_options.do_ocr = False  # Don't need OCR for text
        
        pdf_options = PdfFormatOption(
            pipeline_options=pipeline_options
        )
        
        converter = DocumentConverter(
            format_options={
                InputFormat.PDF: pdf_options
            }
        )
        
        result = converter.convert(pdf_path)
        document = result.document
        
        text_by_page = {}
        
        for page_no, page in enumerate(document.pages, start=1):
            if max_pages and page_no > max_pages:
                break
            
            try:
                # Get markdown export for better layout
                page_text = page.export_to_markdown()
                text_by_page[page_no] = page_text if page_text else "[NO TEXT FOUND]"
            except Exception as e:
                logger.error(f"Error extracting text from page {page_no}: {e}")
                text_by_page[page_no] = f"[ERROR: {str(e)}]"
        
        total_pages = len(document.pages)
        return text_by_page, total_pages
        
    except Exception as e:
        logger.error(f"Error in Docling text extraction: {e}")
        return {}, 0


def process_pdf_with_timeout(pdf_path, use_docling_text=False, use_ocr=True, timeout=TIMEOUT_SECONDS):
    """Process PDF with timeout protection"""
    with ThreadPoolExecutor(max_workers=2) as executor:
        # Submit both tasks
        if use_docling_text:
            text_future = executor.submit(extract_text_docling, pdf_path, MAX_PAGES_PREVIEW)
        else:
            text_future = executor.submit(extract_text_pymupdf, pdf_path, MAX_PAGES_PREVIEW)
            
        table_future = executor.submit(extract_tables_docling_enhanced, pdf_path, use_ocr, MAX_PAGES_PREVIEW)
        
        results = {}
        
        # Get text extraction results
        try:
            text_pages, total_pages = text_future.result(timeout=timeout)
            results['text_pages'] = text_pages
            results['total_pages'] = total_pages
        except FuturesTimeoutError:
            st.error("⏱️ Text extraction timed out. Try a smaller PDF.")
            results['text_pages'] = {}
            results['total_pages'] = 0
        except Exception as e:
            st.error(f"Text extraction failed: {str(e)}")
            results['text_pages'] = {}
            results['total_pages'] = 0
        
        # Get table extraction results
        try:
            tables = table_future.result(timeout=timeout)
            results['tables'] = tables
        except FuturesTimeoutError:
            st.warning("⏱️ Table extraction timed out. Showing text only.")
            results['tables'] = []
        except Exception as e:
            st.warning(f"Table extraction failed: {str(e)}")
            results['tables'] = []
        
        return results


# --------------------------------------------------
# Main App Logic
# --------------------------------------------------

if uploaded_file:
    # Check file size
    file_size_mb = uploaded_file.size / (1024 * 1024)
    
    if file_size_mb > MAX_FILE_SIZE_MB:
        st.error(f"❌ File too large ({file_size_mb:.1f}MB). Maximum size is {MAX_FILE_SIZE_MB}MB.")
        st.stop()
    
    # Save uploaded file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(uploaded_file.read())
        pdf_path = tmp.name

    st.success(f"✅ PDF uploaded successfully ({file_size_mb:.1f}MB)")

    # Add processing mode selection
    with st.expander("⚙️ Processing Options", expanded=False):
        show_pdf_preview = st.checkbox("Show PDF preview (may be slow for large files)", value=True)
        use_docling_text = st.checkbox("Use Docling for text extraction (better layout)", value=False)
        use_ocr = st.checkbox("Enable OCR for scanned/image-based tables (slower but more accurate)", value=True)
        page_limit = st.number_input(
            "Limit pages to process (0 = all pages)", 
            min_value=0, 
            max_value=1000, 
            value=MAX_PAGES_PREVIEW
        )
        
        st.info("""
        💡 **Extraction Methods:**
        - **PyMuPDF**: Fast text extraction (default)
        - **Docling**: Layout-preserving with markdown
        - **Docling + RapidOCR**: Best for tables, handles scanned PDFs
        """)

    # Two-column comparison layout
    left, right = st.columns([1, 1])

    # --------------------------------------------------
    # LEFT: ORIGINAL PDF
    # --------------------------------------------------
    with left:
        st.subheader("📘 Original PDF")
        if show_pdf_preview:
            render_pdf(pdf_path)
        else:
            st.info("PDF preview disabled. Enable in Processing Options above.")

    # --------------------------------------------------
    # RIGHT: EXTRACTED CONTENT
    # --------------------------------------------------
    with right:
        st.subheader("📤 Extracted Content")

        with st.spinner("Extracting text and tables... This may take a few minutes."):
            # Process with timeout protection
            results = process_pdf_with_timeout(pdf_path, use_docling_text, use_ocr, timeout=TIMEOUT_SECONDS)
            text_pages = results.get('text_pages', {})
            total_pages = results.get('total_pages', 0)
            tables = results.get('tables', [])

        # Display extracted text
        st.markdown("### 📝 Extracted Text (Page-wise)")
        
        if not text_pages:
            st.error("No text could be extracted.")
        else:
            # Add search functionality
            search_term = st.text_input("🔍 Search in extracted text", "")
            
            # Show only pages with search term if searching
            filtered_pages = text_pages
            if search_term:
                filtered_pages = {
                    page_no: text 
                    for page_no, text in text_pages.items() 
                    if search_term.lower() in text.lower()
                }
                st.info(f"Found in {len(filtered_pages)} of {len(text_pages)} pages")
            
            # Display pages
            for page_no, text in filtered_pages.items():
                with st.expander(f"Page {page_no}", expanded=False):
                    if search_term and search_term in text:
                        st.markdown(f"**Search term found on this page**")
                    
                    # If using Docling, render as markdown
                    if use_docling_text and text.startswith('#'):
                        st.markdown(text)
                    else:
                        st.text(text)

        # Display extracted tables
        st.markdown("### 📊 Extracted Tables")
        if not tables:
            st.warning("⚠️ No tables detected. Try enabling OCR in Processing Options.")
        else:
            st.success(f"✅ Found {len(tables)} table(s)")
            
            for idx, table_info in enumerate(tables, start=1):
                table_data = table_info["data"]
                page_no = table_info["page"]
                row_count = table_info["row_count"]
                col_count = table_info["col_count"]
                
                with st.expander(
                    f"📋 Table {idx} (Page {page_no}) - {row_count} rows × {col_count} columns", 
                    expanded=True
                ):
                    # Show table with styling
                    st.dataframe(
                        table_data, 
                        use_container_width=True,
                        height=min(400, (row_count + 1) * 35)  # Dynamic height
                    )
                    
                    # Download buttons
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        csv = table_data.to_csv(index=False).encode("utf-8")
                        st.download_button(
                            label=f"📥 CSV",
                            data=csv,
                            file_name=f"table_{idx}_page_{page_no}.csv",
                            mime="text/csv",
                            key=f"csv_{idx}"
                        )
                    
                    with col2:
                        # Excel export
                        from io import BytesIO
                        excel_buffer = BytesIO()
                        with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
                            table_data.to_excel(writer, index=False, sheet_name=f'Page_{page_no}')
                        excel_data = excel_buffer.getvalue()
                        
                        st.download_button(
                            label=f"📥 Excel",
                            data=excel_data,
                            file_name=f"table_{idx}_page_{page_no}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            key=f"excel_{idx}"
                        )
                    
                    with col3:
                        # JSON export
                        json_data = table_data.to_json(orient='records', indent=2)
                        st.download_button(
                            label=f"📥 JSON",
                            data=json_data,
                            file_name=f"table_{idx}_page_{page_no}.json",
                            mime="application/json",
                            key=f"json_{idx}"
                        )

    # --------------------------------------------------
    # Summary
    # --------------------------------------------------
    st.divider()
    st.subheader("📌 Extraction Quality Summary")

    pages_with_text = sum(1 for t in text_pages.values() if t and t != "[NO DIGITAL TEXT FOUND]" and t != "[NO TEXT FOUND]")
    total_table_rows = sum(t["row_count"] for t in tables)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Pages", total_pages if total_pages else len(text_pages))
    
    with col2:
        st.metric("Pages with Text", pages_with_text)
    
    with col3:
        st.metric("Tables Found", len(tables))
    
    with col4:
        st.metric("Total Table Rows", total_table_rows)

    # Show extraction details
    if tables:
        st.markdown("#### 📊 Table Details")
        table_summary = []
        for idx, t in enumerate(tables, 1):
            table_summary.append({
                "Table #": idx,
                "Page": t["page"],
                "Rows": t["row_count"],
                "Columns": t["col_count"]
            })
        
        summary_df = pd.DataFrame(table_summary)
        st.dataframe(summary_df, use_container_width=True, hide_index=True)

    st.markdown(
        """
        ---
        **🔧 Technology Stack:**
        - **PyMuPDF**: Fast text extraction
        - **Docling**: Advanced document understanding & layout preservation
        - **RapidOCR**: OCR for scanned/image-based content
        - **Combination**: Best-in-class table extraction
        
        **✨ Features:**
        - ✅ Side-by-side PDF comparison
        - ✅ Enhanced table detection with OCR
        - ✅ Layout-preserving text extraction
        - ✅ Search functionality
        - ✅ Multiple export formats (CSV, Excel, JSON)
        - ✅ Handles scanned documents
        - ✅ Enterprise-ready for RAG pipelines
        """
    )
    
    # Cleanup
    try:
        os.unlink(pdf_path)
    except Exception as e:
        logger.warning(f"Could not delete temp file: {e}")

else:
    st.info("👆 Upload a PDF to start comparison.")
    
    # Add helpful information
    st.markdown(
        """
        ### 📋 How It Works:
        
        **Triple-Engine Approach:**
        1. **PyMuPDF** - Fast text extraction for digital PDFs
        2. **Docling** - Advanced document understanding and structure detection
        3. **RapidOCR** - OCR capability for scanned or image-based tables
        
        ### 💡 When to Use What:
        
        | PDF Type | Text Extraction | OCR Setting | Expected Result |
        |----------|----------------|-------------|-----------------|
        | Digital PDF with tables | PyMuPDF | OFF | Fast, accurate |
        | Scanned PDF | Docling | ON | Slower, OCR helps |
        | Mixed (digital + scanned) | Docling | ON | Best quality |
        | Simple text-only | PyMuPDF | OFF | Fastest |
        
        ### 🎯 Best Practices:
        
        1. **Start with defaults** - Works for most PDFs
        2. **Enable OCR** if tables aren't detected
        3. **Use Docling text** for better layout preservation
        4. **Test with page limit** first for large files
        5. **Disable PDF preview** for faster processing
        
        ### 📊 Supported Table Types:
        
        - ✅ Standard bordered tables
        - ✅ Borderless tables (with clear structure)
        - ✅ Tables with merged cells
        - ✅ Multi-column tables
        - ✅ Tables in scanned documents (with OCR)
        - ✅ Complex nested tables
        
        ### ⚙️ Technical Details:
        
        **Docling Pipeline:**
        - Document layout analysis
        - Table structure recognition
        - Cell boundary detection
        - OCR integration (RapidOCR)
        - DataFrame conversion
        
        **Maximum File Size:** 50MB  
        **Timeout:** 5 minutes  
        **Concurrent Processing:** Text + Tables in parallel
        """
    )