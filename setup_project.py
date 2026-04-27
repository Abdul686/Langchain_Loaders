import os

BASE_DIR = "Langchain_loaders"

DIRECTORIES = [
    "data/pdf",
    "data/docx",
    "data/pptx",
    "data/txt",
    "data/csv",
    "data/xlsx",
    "data/json",
    "data/html",
    "data/md",
    "data/email",
    "data/images",
    "data/audio",
    "data/video",
    "data/scanned",
    "data/misc",

    "loaders",
    "chunking",
    "embeddings",
    "vectorstore"
]

FILES = [
    "app.py",
    "README.md",
    "loaders/document_loader.py",
    "chunking/splitter.py",
    "embeddings/embedder.py",
    "vectorstore/store.py"
]


def create_project_structure():
    # Create base directory
    os.makedirs(BASE_DIR, exist_ok=True)

    # Create directories
    for directory in DIRECTORIES:
        path = os.path.join(BASE_DIR, directory)
        os.makedirs(path, exist_ok=True)

    # Create empty files
    for file in FILES:
        path = os.path.join(BASE_DIR, file)
        if not os.path.exists(path):
            with open(path, "w") as f:
                pass

    print("✅ RAG POC project structure created successfully!")


if __name__ == "__main__":
    create_project_structure()
