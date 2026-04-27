import streamlit as st
import fitz  # PyMuPDF
import pdfplumber
import pandas as pd
import tempfile
import base64
from concurrent.futures import ThreadPoolExecutor, TimeoutError
import logging
import os

# --------------------------------------------------
# Streamlit Config
# --------------------------------------------------
st.set_page_config(layout="wide")
st.title("📑 PDF Extraction Quality Comparator")
st.caption("Original PDF vs Extracted Text & Tables (No OCR)")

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
    """Extract text with pagination support and error handling"""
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
def extract_tables_pdfplumber(pdf_path, max_pages=None):
    """Extract tables using pdfplumber with better formatting"""
    try:
        tables = []
        
        with pdfplumber.open(pdf_path) as pdf:
            total_pages = len(pdf.pages)
            pages_to_process = min(total_pages, max_pages) if max_pages else total_pages
            
            for i in range(pages_to_process):
                try:
                    page = pdf.pages[i]
                    page_no = i + 1
                    
                    # Extract tables from this page
                    page_tables = page.extract_tables()
                    
                    if page_tables:
                        for table_idx, table in enumerate(page_tables):
                            if table and len(table) > 0:
                                # Convert to DataFrame
                                # First row is usually headers
                                if len(table) > 1:
                                    headers = table[0]
                                    data = table[1:]
                                    
                                    # Clean headers - remove None and empty strings
                                    headers = [str(h) if h is not None else f"Column_{idx}" 
                                             for idx, h in enumerate(headers)]
                                    
                                    # Create DataFrame
                                    df = pd.DataFrame(data, columns=headers)
                                    
                                    # Clean the data - replace None with empty string
                                    df = df.fillna('')
                                    
                                    # Skip if completely empty
                                    if df.empty or df.to_string().strip() == '':
                                        continue
                                    
                                    tables.append({
                                        "page": page_no,
                                        "table_num": table_idx + 1,
                                        "data": df,
                                        "row_count": len(df),
                                        "col_count": len(df.columns)
                                    })
                                    
                except Exception as e:
                    logger.warning(f"Error extracting tables from page {i+1}: {e}")
                    continue
        
        return tables
        
    except Exception as e:
        logger.error(f"Critical error in table extraction: {e}")
        st.error(f"Table extraction failed: {str(e)}")
        return []


@st.cache_data(show_spinner=False, ttl=3600)
def extract_text_with_layout_pdfplumber(pdf_path, max_pages=None):
    """Extract text preserving layout using pdfplumber"""
    try:
        text_by_page = {}
        
        with pdfplumber.open(pdf_path) as pdf:
            total_pages = len(pdf.pages)
            pages_to_process = min(total_pages, max_pages) if max_pages else total_pages
            
            for i in range(pages_to_process):
                try:
                    page = pdf.pages[i]
                    text = page.extract_text()
                    text_by_page[i + 1] = text if text else "[NO DIGITAL TEXT FOUND]"
                except Exception as e:
                    logger.error(f"Error extracting text from page {i+1}: {e}")
                    text_by_page[i + 1] = f"[ERROR EXTRACTING TEXT: {str(e)}]"
        
        return text_by_page, total_pages
        
    except Exception as e:
        logger.error(f"Error in text extraction: {e}")
        return {}, 0


def process_pdf_with_timeout(pdf_path, use_layout_text=False, timeout=TIMEOUT_SECONDS):
    """Process PDF with timeout protection"""
    with ThreadPoolExecutor(max_workers=2) as executor:
        # Submit both tasks
        if use_layout_text:
            text_future = executor.submit(extract_text_with_layout_pdfplumber, pdf_path, MAX_PAGES_PREVIEW)
        else:
            text_future = executor.submit(extract_text_pymupdf, pdf_path, MAX_PAGES_PREVIEW)
            
        table_future = executor.submit(extract_tables_pdfplumber, pdf_path, MAX_PAGES_PREVIEW)
        
        results = {}
        
        # Get text extraction results
        try:
            text_pages, total_pages = text_future.result(timeout=timeout)
            results['text_pages'] = text_pages
            results['total_pages'] = total_pages
        except TimeoutError:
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
        except TimeoutError:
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
        use_layout_text = st.checkbox("Use layout-preserving text extraction (pdfplumber)", value=False)
        page_limit = st.number_input(
            "Limit pages to process (0 = all pages)", 
            min_value=0, 
            max_value=1000, 
            value=MAX_PAGES_PREVIEW
        )
        
        st.info("💡 **Tip:** pdfplumber is better at preserving text layout and extracting complex tables.")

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
            results = process_pdf_with_timeout(pdf_path, use_layout_text, timeout=TIMEOUT_SECONDS)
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
                        # Highlight search term (simple approach)
                        st.markdown(f"**Search term found on this page**")
                    st.text(text)

        # Display extracted tables
        st.markdown("### 📊 Extracted Tables")
        if not tables:
            st.warning("No tables detected. Try using pdfplumber text extraction in Processing Options.")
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
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        csv = table_data.to_csv(index=False).encode("utf-8")
                        st.download_button(
                            label=f"📥 Download as CSV",
                            data=csv,
                            file_name=f"table_{idx}_page_{page_no}.csv",
                            mime="text/csv",
                            key=f"csv_{idx}"
                        )
                    
                    with col2:
                        # Excel export
                        excel_buffer = pd.ExcelWriter(f'table_{idx}.xlsx', engine='openpyxl')
                        table_data.to_excel(excel_buffer, index=False, sheet_name=f'Page_{page_no}')
                        excel_buffer.close()
                        
                        with open(f'table_{idx}.xlsx', 'rb') as f:
                            excel_data = f.read()
                        
                        st.download_button(
                            label=f"📥 Download as Excel",
                            data=excel_data,
                            file_name=f"table_{idx}_page_{page_no}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            key=f"excel_{idx}"
                        )
                        
                        # Cleanup temp Excel file
                        try:
                            os.remove(f'table_{idx}.xlsx')
                        except:
                            pass

    # --------------------------------------------------
    # Summary
    # --------------------------------------------------
    st.divider()
    st.subheader("📌 Extraction Quality Summary")

    pages_with_text = sum(1 for t in text_pages.values() if t and t != "[NO DIGITAL TEXT FOUND]")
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
        **Features:**
        - ✅ Side-by-side PDF comparison
        - ✅ pdfplumber for accurate table extraction
        - ✅ Layout-preserving text extraction
        - ✅ Search functionality
        - ✅ CSV & Excel export for tables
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
        
        1. **Text Extraction:** Uses PyMuPDF (fast) or pdfplumber (layout-preserving)
        2. **Table Detection:** Uses pdfplumber to detect and extract tables accurately
        3. **Side-by-Side View:** Compare original PDF with extracted content
        4. **Export Options:** Download tables as CSV or Excel
        
        ### 💡 Tips for Best Results:
        
        - **For text-heavy PDFs:** Use default PyMuPDF extraction (faster)
        - **For complex layouts:** Enable pdfplumber text extraction (better layout)
        - **For tables:** pdfplumber works best with well-formatted tables
        - **Large files:** Disable PDF preview and set page limits
        - **Maximum file size:** 50MB
        
        ### 🔧 Supported Table Types:
        
        - ✅ Standard bordered tables
        - ✅ Tables with headers
        - ✅ Multi-column tables
        - ✅ Nested tables (basic support)
        - ⚠️ OCR required for scanned PDFs
        """
    )