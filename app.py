import streamlit as st
import os
from PyPDF2 import PdfReader
import docx
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.text_splitter import CharacterTextSplitter
from langchain_community.vectorstores import FAISS
from streamlit_chat import message
import google.generativeai as genai
import pandas as pd

@st.cache_resource
def get_embeddings():
    return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

def main():
    st.set_page_config(page_title="DocumentGPT", page_icon=":books:")
    st.header("DocumentGPT")
    st.write("Ask questions about your documents.")

    if "vetorestore" not in st.session_state:
        st.session_state.vetorestore = None
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "gemini_api_key" not in st.session_state:
        st.session_state.gemini_api_key = None
    if "summary" not in st.session_state:
        st.session_state.summary = ""

    with st.sidebar:
        st.title("Settings")
        st.markdown("---")
        uploaded_files = st.file_uploader("Upload your file", type=['pdf', 'docx', 'txt', 'csv'], accept_multiple_files=True)
        st.session_state.gemini_api_key = st.text_input("Gemini API Key", type="password")
        model_name = st.selectbox("Select Model", ["gemini-pro", "gemini-1.0-pro", "gemini-2.0-flash-lite"])
        temperature = st.slider("Temperature", min_value=0.0, max_value=1.0, value=0.7, step=0.1)
        process = st.button("Process")
        summarize = st.button("Summarize")
        if st.button("Clear Chat"):
            st.session_state.chat_history = []
            st.session_state.vetorestore = None
            st.session_state.summary = ""


    if process:
        if not st.session_state.gemini_api_key:
            st.info("Please add your Gemini API key to continue.")
            st.stop()
        with st.spinner("Processing documents..."):
            files_text = get_files_text(uploaded_files)
            text_chunks = get_text_chunks(files_text)
            vetorestore = get_vectorstore(text_chunks)
            st.session_state.vetorestore = vetorestore
            st.session_state.chat_history = []
            st.session_state.summary = ""
        st.success("Processing complete!")

    if summarize:
        if st.session_state.vetorestore:
            get_summary(model_name, temperature)
        else:
            st.info("Please upload and process documents before summarizing.")

    if st.session_state.summary:
        st.subheader("Summary")
        st.write(st.session_state.summary)

    if st.session_state.vetorestore:
        user_question = st.chat_input("Ask Question about your files.")
        if user_question:
            handle_userinput(user_question, st.session_state.vetorestore, model_name, temperature)

    response_container = st.container()
    with response_container:
        for i, msg in enumerate(st.session_state.chat_history):
            if msg["role"] == "user":
                message(msg["content"], is_user=True, key=str(i) + '_user')
            else:
                message(msg["content"], key=str(i) + '_assistant')

def get_files_text(uploaded_files):
    text = ""
    for uploaded_file in uploaded_files:
        split_tup = os.path.splitext(uploaded_file.name)
        file_extension = split_tup[1]
        if file_extension == ".pdf":
            text += get_pdf_text(uploaded_file)
        elif file_extension == ".docx":
            text += get_docx_text(uploaded_file)
        elif file_extension == ".txt":
            text += get_txt_text(uploaded_file)
        elif file_extension == ".csv":
            text += get_csv_text(uploaded_file)
    return text

def get_pdf_text(pdf):
    pdf_reader = PdfReader(pdf)
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text()
    return text

def get_docx_text(file):
    doc = docx.Document(file)
    allText = []
    for docpara in doc.paragraphs:
        allText.append(docpara.text)
    text = ' '.join(allText)
    return text

def get_txt_text(file):
    return file.getvalue().decode("utf-8")

def get_csv_text(file):
    df = pd.read_csv(file)
    return df.to_string()

def get_text_chunks(text):
    text_splitter = CharacterTextSplitter(
        separator="\n",
        chunk_size=900,
        chunk_overlap=100,
        length_function=len
    )
    chunks = text_splitter.split_text(text)
    return chunks

def get_vectorstore(text_chunks):
    embeddings = get_embeddings()
    knowledge_base = FAISS.from_texts(text_chunks, embeddings)
    return knowledge_base

def get_relevant_chunks(vetorestore, user_question, top_k=3):
    docs = vetorestore.similarity_search(user_question, k=top_k)
    return "\n".join([doc.page_content for doc in docs])

def get_summary(model_name, temperature):
    with st.spinner("Generating summary..."):
        # In a real app, you'd pass the document text to the model.
        # Here, we'll just use the entire vector store for context.
        all_docs = st.session_state.vetorestore.similarity_search(query="", k=100) # A bit of a hack to get all docs
        full_context = "\n".join([doc.page_content for doc in all_docs])

        genai.configure(api_key=st.session_state.gemini_api_key)
        model = genai.GenerativeModel(model_name)
        prompt = f"Please provide a concise summary of the following text:\n\n{full_context}"
        try:
            response = model.generate_content(prompt, generation_config=genai.types.GenerationConfig(temperature=temperature))
            summary = response.text.strip()
            st.session_state.summary = summary
        except Exception as e:
            st.error(f"An error occurred: {e}")
            st.session_state.summary = "Sorry, I encountered an error while generating the summary."


def handle_userinput(user_question, vetorestore, model_name, temperature):
    with st.spinner("Generating response..."):
        # Retrieve relevant context
        context = get_relevant_chunks(vetorestore, user_question)
        genai.configure(api_key=st.session_state.gemini_api_key)
        model = genai.GenerativeModel(model_name)
        prompt = f"Context:\n{context}\n\nQuestion: {user_question}\nAnswer:"
        try:
            response = model.generate_content(prompt, generation_config=genai.types.GenerationConfig(temperature=temperature))
            answer = response.text.strip()
        except Exception as e:
            st.error(f"An error occurred: {e}")
            answer = "Sorry, I encountered an error while generating the response."

    # Save chat history
    st.session_state.chat_history.append({"role": "user", "content": user_question})
    st.session_state.chat_history.append({"role": "assistant", "content": answer})

if __name__ == '__main__':
    main()




