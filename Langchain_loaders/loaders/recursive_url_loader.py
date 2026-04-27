import os
from langchain_community.document_loaders import RecursiveUrlLoader
from bs4 import BeautifulSoup

os.environ["USER_AGENT"] = "Mozilla/5.0 (Enterprise RAG Crawler)"

START_URL = "https://python.langchain.com/docs/introduction/"

def extract_main_content(html: str) -> str:
    """
    Clean HTML and return meaningful page content
    """
    soup = BeautifulSoup(html, "html.parser")

    # Try to extract <main> first (docs sites)
    main = soup.find("main")
    if main:
        return main.get_text(separator="\n", strip=True)

    # Fallback: body text
    return soup.get_text(separator="\n", strip=True)

loader = RecursiveUrlLoader(
    url=START_URL,
    max_depth=2,
    use_async=False,   # Windows safe
    extractor=extract_main_content,
)

documents = loader.load()

print(f"Total pages crawled: {len(documents)}\n")

for i, doc in enumerate(documents[:3], start=1):
    print(f"--- Document {i} ---")
    print(f"Source: {doc.metadata.get('source')}")
    print(doc.page_content[:500])
    print()
