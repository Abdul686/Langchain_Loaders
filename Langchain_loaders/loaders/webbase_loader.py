# # import os
# # from langchain_community.document_loaders import WebBaseLoader

# # os.environ["USER_AGENT"] = "Mozilla/5.0 (LangChain RAG Bot)"


# # url="https://www.geeksforgeeks.org/nlp/rag-architecture/"
# # loader = WebBaseLoader(url)

# # docs=loader.load()
# # print(len(docs))
# # print(docs[0].page_content)



# import os
# from langchain_community.document_loaders import WebBaseLoader
# from langchain_openai import ChatOpenAI
# from langchain_core.output_parsers import StrOutputParser
# from langchain_core.prompts import PromptTemplate
# from dotenv import load_dotenv

# os.environ["USER_AGENT"] = "Mozilla/5.0 (LangChain RAG Bot)"

# load_dotenv()

# model = ChatOpenAI()

# prompt = PromptTemplate(
#     template='Answer the following question \n {question} from the following text - \n {text}',
#     input_variables=['question','text']
# )

# parser = StrOutputParser()

# url = 'https://www.geeksforgeeks.org/nlp/rag-architecture/'
# loader = WebBaseLoader(url)

# docs = loader.load()


# chain = prompt | model | parser

# print(chain.invoke({'question':'What is the topic that we are talking about?', 'text':docs[0].page_content}))


import os
from langchain_community.document_loaders import WebBaseLoader
from langchain_community.chat_models import ChatOllama
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate

# Set User-Agent to avoid website blocking
os.environ["USER_AGENT"] = "Mozilla/5.0 (LangChain RAG Bot)"

# ✅ Use Ollama instead of ChatOpenAI
model = ChatOllama(
    model="llama3",
    temperature=0
)

prompt = PromptTemplate(
    template="""
Answer the following question using ONLY the given text.

Question:
{question}

Text:
{text}
""",
    input_variables=["question", "text"]
)

parser = StrOutputParser()

url = "https://www.geeksforgeeks.org/nlp/rag-architecture/"
loader = WebBaseLoader(url)

docs = loader.load()

chain = prompt | model | parser

response = chain.invoke({
    "question": "What is the topic that we are talking about?",
    "text": docs[0].page_content
})

print(response)
