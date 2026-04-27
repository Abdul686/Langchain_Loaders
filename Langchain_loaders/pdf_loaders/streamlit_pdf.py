import streamlit as st
import fitz  # PyMuPDF
import pandas as pd
import tempfile
import base64
from docling.document_converter import DocumentConverter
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
def extract_tables_docling(pdf_path, max_pages=None):
    """Extract tables with timeout and error handling"""
    try:
        converter = DocumentConverter()
        
        # Convert with timeout protection
        try:
            result = converter.convert(pdf_path)
        except Exception as e:
            logger.error(f"Docling conversion error: {e}")
            st.warning(f"⚠️ Table extraction encountered an issue: {str(e)}")
            return []

        document = result.document
        tables = []
        pages_processed = 0

        for page_no, page in enumerate(document.pages, start=1):
            # Limit pages if specified
            if max_pages and page_no > max_pages:
                break
                
            pages_processed = page_no
            
            for element in page.elements:
                if element.type == "table":
                    try:
                        df = element.to_pandas()
                        
                        # Skip empty tables
                        if df.empty:
                            continue
                            
                        tables.append({
                            "page": page_no,
                            "data": df
                        })
                    except Exception as e:
                        logger.warning(f"Error converting table on page {page_no}: {e}")
                        continue

        return tables
        
    except Exception as e:
        logger.error(f"Critical error in table extraction: {e}")
        st.error(f"Table extraction failed: {str(e)}")
        return []


def process_pdf_with_timeout(pdf_path, timeout=TIMEOUT_SECONDS):
    """Process PDF with timeout protection"""
    with ThreadPoolExecutor(max_workers=2) as executor:
        # Submit both tasks
        text_future = executor.submit(extract_text_pymupdf, pdf_path, MAX_PAGES_PREVIEW)
        table_future = executor.submit(extract_tables_docling, pdf_path, MAX_PAGES_PREVIEW)
        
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
        page_limit = st.number_input(
            "Limit pages to process (0 = all pages)", 
            min_value=0, 
            max_value=1000, 
            value=MAX_PAGES_PREVIEW
        )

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
            results = process_pdf_with_timeout(pdf_path, timeout=TIMEOUT_SECONDS)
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
            st.warning("No tables detected.")
        else:
            for idx, table in enumerate(tables, start=1):
                with st.expander(f"Table {idx} (Page {table['page']})", expanded=True):
                    st.dataframe(table["data"], use_container_width=True)

                    csv = table["data"].to_csv(index=False).encode("utf-8")
                    st.download_button(
                        label=f"📥 Download Table {idx} (CSV)",
                        data=csv,
                        file_name=f"table_{idx}_page_{table['page']}.csv",
                        mime="text/csv",
                        key=f"download_{idx}"
                    )

    # --------------------------------------------------
    # Summary
    # --------------------------------------------------
    st.divider()
    st.subheader("📌 Extraction Quality Summary")

    pages_with_text = sum(1 for t in text_pages.values() if t and t != "[NO DIGITAL TEXT FOUND]")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Pages", total_pages if total_pages else len(text_pages))
    
    with col2:
        st.metric("Pages with Text", pages_with_text)
    
    with col3:
        st.metric("Tables Extracted", len(tables))

    st.markdown(
        """
        **Features:**
        - ✔ Visual side-by-side QA  
        - ✔ Ideal for enterprise policy validation  
        - ✔ Ready for RAG ingestion pipelines
        - ✔ Search functionality for extracted text
        - ✔ CSV export for tables
        """
    )
    
    # Cleanup
    try:
        os.unlink(pdf_path)
    except Exception as e:
        logger.warning(f"Could not delete temp file: {e}")

else:
    st.info("👆 Upload a PDF to start comparison.")
    st.markdown(
        """
        ### 📋 Tips for Best Performance:
        - Keep PDFs under 50MB
        - For large documents, disable PDF preview
        - Adjust page limit in Processing Options
        - Text extraction is faster than table extraction
        """
    )