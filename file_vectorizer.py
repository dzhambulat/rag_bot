import os
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import FAISS
from langchain.text_splitter import CharacterTextSplitter
from dotenv import load_dotenv, find_dotenv
from content_loader import load_texts_from_json

load_dotenv()

OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

DOCUMENTS = load_texts_from_json("data/documents.json")

text_splitter = CharacterTextSplitter(chunk_size=200, chunk_overlap=0)
docs = []
for doc in DOCUMENTS:
    docs.extend(text_splitter.split_text(doc))

embeddings = OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY)

# FAISS persistence directory
FAISS_INDEX_DIR = "./faiss_index"

# Load existing FAISS index if available; otherwise, build and save
vectorstore = None

try:
    if os.path.isdir(FAISS_INDEX_DIR):
        vectorstore = FAISS.load_local(FAISS_INDEX_DIR, embeddings, allow_dangerous_deserialization=True)
except Exception as e:
    print(f"Could not load existing FAISS index: {e}")

if vectorstore is None:
    vectorstore = FAISS.from_texts(docs, embeddings)
    try:
        vectorstore.save_local(FAISS_INDEX_DIR)
    except Exception as e:
        print(f"Could not save FAISS index: {e}")

retriever = vectorstore.as_retriever()