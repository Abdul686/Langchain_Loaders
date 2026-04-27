from langchain_text_splitters import CharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader

loader = PyPDFLoader(r'D:\Desktop\Langchain_loaders\Langchain_loaders\data\pdf\01_ml-overview_notes.pdf')

docs=loader.load()

splitter = CharacterTextSplitter(
    chunk_size=100,
    chunk_overlap=0,
    separator='',
    add_start_index=True
)

chunks = splitter.split_documents(docs)

print(f"Total pages loaded: {len(docs)}")
print(f"Total chunks created: {len(chunks)}")
print(chunks[0].metadata)