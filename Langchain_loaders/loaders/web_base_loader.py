# from langchain_community.document_loaders import WebBaseLoader

# loader = WebBaseLoader('https://python.langchain.com/docs/introduction/')
# docs = loader.load()

# print(docs[0].page_content[:500]) # view first 500 characters

import os
os.environ["USER_AGENT"] = "Mozilla/5.0 (LangChain RAG Bot)"

from langchain_community.document_loaders import WebBaseLoader


loader = WebBaseLoader(
    web_paths=["https://python.langchain.com/docs/introduction/"],
    bs_kwargs=dict(
        parse_only=None  # keep full page, configurable later
    ),
)

docs = loader.load()

print("Characters loaded:", len(docs[0].page_content))
print(docs[0].page_content[:500])
