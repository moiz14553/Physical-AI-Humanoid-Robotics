import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

# Modern Imports (LangChain 0.3+)
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_qdrant import QdrantVectorStore
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

load_dotenv()
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 1. Embeddings
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# 2. Qdrant Setup
url = os.getenv("QDRANT_URL")
if url and not url.endswith(":6333"): 
    url = f"{url.rstrip('/')}:6333"

vector_store = QdrantVectorStore.from_existing_collection(
    embedding=embeddings,
    collection_name="robotics_book",
    url=url,
    api_key=os.getenv("QDRANT_API_KEY"),
)
retriever = vector_store.as_retriever()

# Purani line hata dein aur ye naya code likhein:
llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash-latest", # '-latest' zaroor lagayein
    google_api_key=os.getenv("GOOGLE_API_KEY")
)
# 4. Prompt Template
template = """Answer the question based only on the following context:
{context}

Question: {question}
"""
prompt = ChatPromptTemplate.from_template(template)

# 5. Simple RAG Chain (No 'langchain.chains' needed)
def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

rag_chain = (
    {"context": retriever | format_docs, "question": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)

class Question(BaseModel):
    query: str

@app.post("/chat")
async def chat(question: Question):
    try:
        # Chain ko call karne ka tareeqa
        answer = rag_chain.invoke(question.query)
        return {"answer": answer}
    except Exception as e:
        print(f"Error: {e}")
        return {"error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)