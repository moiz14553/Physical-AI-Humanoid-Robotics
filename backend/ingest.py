import os
from dotenv import load_dotenv
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings # Free model
from langchain_qdrant import QdrantVectorStore

load_dotenv()

def ingest_docs():
    print("--- Step 1: Files load ho rahi hain... ---")
    loader = DirectoryLoader('../website/docs', glob="**/*.md", loader_cls=TextLoader, loader_kwargs={'encoding': 'utf-8'})
    docs = loader.load()

    print("--- Step 2: Chunks banaye ja rahe hain... ---")
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=700, chunk_overlap=100)
    chunks = text_splitter.split_documents(docs)

    url = os.getenv("QDRANT_URL")
    api_key = os.getenv("QDRANT_API_KEY")
    if not url.endswith(":6333"): url = f"{url.rstrip('/')}:6333"

    print("--- Step 3: HuggingFace Embeddings ke sath Qdrant mein upload ---")
    try:
        # Ye local computer par download ho kar chale ga, koi limit nahi
        embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

        QdrantVectorStore.from_documents(
            chunks,
            embeddings,
            url=url,
            api_key=api_key,
            collection_name="robotics_book",
            force_recreate=True
        )
        print("--------------------------------------------------")
        print("MUBARAK HO! Data bina kisi quota limit ke upload ho gaya.")
        print("--------------------------------------------------")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    ingest_docs()