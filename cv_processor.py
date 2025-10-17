from langchain_chroma import Chroma
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.document_loaders import TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
import os 

def get_cv_retriever():
    embedding_function = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
    db = Chroma(persist_directory="chroma_db", embedding_function=embedding_function)
    return db.as_retriever()

def main():
    if os.path.exists("chroma_db"):
        print("CV store already exists. Skipping processing.")
        return
    print("Creating new Chroma database from CV...")

    loader = TextLoader("cv.txt")
    cv = loader.load()

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = text_splitter.split_documents(cv)
    print(f"Split CV into {len(chunks)} chunks.")

    embedding_function = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")

    db = Chroma.from_documents(
        chunks,
        embedding=embedding_function, 
        persist_directory="chroma_db")
    
    print(f"Successfully created and saved the Chroma database with {len(chunks)} chunks at chroma_db.")

if __name__ == "__main__":
    main()