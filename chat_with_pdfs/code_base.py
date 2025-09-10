
import streamlit as st
from PyPDF2 import PdfReader
from langchain.text_splitter import RecursiveCharacterTextSplitter
import os

load_dotenv()

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

def get_pdf_text(pdf_docs):
    for pdf in pdf_docs:
        pdf_reader=PdfReader(pdf)
        for page in pdf_reader.pages:
            text+=page.extract_text()
    return text
def get_chunk_text(text):
    text_splitter=RecursiveCharacterTextSplitter(chunk_size=10000,chunk_overlap=1000)
    chunks=text_splitter.split_text(text_splitter)
    return chunks
def get_vector_store(text_chunck):
    embeddings=GoogleGenerativeAIEmbeddings(model="models/embedding-001")
    vector_store=FAISS.from_texts(text_chunck,embeddings=embeddings)
    vector_store.save_local("faiss_index")
def get_conversational_chain():
    prompt_template="""
Answer the question as detailed as possible from the provided context, Context:\n{context}?\n
Question: \n{question}\n
Answer: 
"""
    model=ChatGoogleGenerativeAI(model="gemini-pro",temperature=0.03)
    chain=load_qa_chain(model,chain_type="stuff",prompt=prompt)
    return chain
def user_input(user_question):
    embeddings=GoogleGenerativeAIEmbeddings(model="models/embedding-001")
    new_db=FAISS.load_local("faiss_index",embeddings)
    chain=get_conversational_chain()
    response=chain({"input_documents":docs,"question":user_question},return_onyl_outputs=True)
    print(response)
    st.write('Reply:',response["output_text"])

def main():
    st.set_page("Chat with multiple pdf's")
    user_question=st.text_input("Ask a question")
    if user_question:
        user_input(user_question)
    with st.sidebar:
        st.title("Menu")
        pdf_docs=st.file_uploader("Upload your pdf files")
        with st.spinner("Processing.."):
            raw_text=get_pdf_text(pdf_docs)
            text_chunks=get_chunk_text(raw_text)
            get_vector_store(text_chunks)
            st.sucess("Done")

