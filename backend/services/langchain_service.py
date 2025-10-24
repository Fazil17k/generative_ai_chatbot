import os
import pandas as pd
from typing import List, Optional
from utils.config import OPENAI_API_KEY, EMBEDDINGS_PROVIDER, DATASET_FILE, VECTORSTORE_PATH
from dotenv import load_dotenv

load_dotenv()

# LangChain + OpenAI
from langchain.llms import OpenAI
from langchain.embeddings import OpenAIEmbeddings
from langchain.docstore.document import Document
from langchain.vectorstores import FAISS
from langchain.chains import RetrievalQA

# Fallback
from sentence_transformers import SentenceTransformer
import numpy as np
import faiss
import pickle

# Globals
_vectorstore: Optional[FAISS] = None
_llm = None

def _load_dataset() -> List[Document]:
    docs = []
    if not DATASET_FILE or not os.path.exists(DATASET_FILE):
        print(f"[langchain_service] No dataset file found at {DATASET_FILE}.")
        return docs

    df = pd.read_csv(DATASET_FILE, low_memory=False)
    # try to detect common column names
    if {"question", "answer"}.issubset(df.columns):
        pairs = zip(df["question"].astype(str), df["answer"].astype(str))
    elif {"prompt", "response"}.issubset(df.columns):
        pairs = zip(df["prompt"].astype(str), df["response"].astype(str))
    else:
        # fallback: first two columns
        if df.shape[1] >= 2:
            pairs = zip(df.iloc[:,0].astype(str), df.iloc[:,1].astype(str))
        else:
            return docs

    for q, a in pairs:
        text = f"Q: {q}\nA: {a}"
        docs.append(Document(page_content=text))
    return docs

def _ensure_vectorstore() -> Optional[FAISS]:
    global _vectorstore
    if _vectorstore is not None:
        return _vectorstore

    docs = _load_dataset()
    if len(docs) == 0:
        return None

    # Use OpenAI embeddings if requested and key present
    if EMBEDDINGS_PROVIDER == "openai" and OPENAI_API_KEY:
        embeddings = OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY)
        _vectorstore = FAISS.from_documents(docs, embeddings)
        # optional: save to disk
        try:
            _vectorstore.save_local(os.path.splitext(VECTORSTORE_PATH)[0])
        except Exception:
            pass
        return _vectorstore

    # Else fallback to sentence-transformers + faiss
    model = SentenceTransformer("all-MiniLM-L6-v2")
    texts = [d.page_content for d in docs]
    embs = model.encode(texts, show_progress_bar=True, convert_to_numpy=True)

    dim = embs.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embs)
    # We will use LangChain's FAISS wrapper for convenience: instantiate from arrays + docs
    _vectorstore = FAISS(embs, docs, index)
    return _vectorstore

def _get_llm():
    global _llm
    if _llm:
        return _llm
    # Use OpenAI LLM; recommended to set OPENAI_API_KEY
    if OPENAI_API_KEY:
        _llm = OpenAI(openai_api_key=OPENAI_API_KEY, temperature=0.2)
    else:
        # create without key — will likely error if calls are made; user should set key
        _llm = OpenAI(temperature=0.2)
    return _llm

def generate_response(user_input: str, k: int = 4) -> str:
    """
    Retrieve relevant docs from dataset and generate an answer using LLM with context.
    """
    vs = _ensure_vectorstore()
    llm = _get_llm()

    if vs is not None:
        # Use LangChain's RetrievalQA wrapper for convenience
        retriever = vs.as_retriever(search_kwargs={"k": k})
        qa = RetrievalQA.from_chain_type(llm=llm, chain_type="stuff", retriever=retriever)
        try:
            answer = qa.run(user_input)
            return answer
        except Exception as e:
            # fallback: just call LLM without retrieval
            prompt = f"User: {user_input}\nAnswer concisely:"
            return llm(prompt)
    else:
        # No vectorstore/dataset: direct LLM completion
        prompt = f"You are a helpful assistant.\nUser: {user_input}\nAssistant:"
        return llm(prompt)
