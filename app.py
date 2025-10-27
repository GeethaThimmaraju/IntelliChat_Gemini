import streamlit as st
import tempfile
import requests
import os
from PyPDF2 import PdfReader
import google.generativeai as genai  # ✅ For Gemini API

# ----------------------------------------------------
# ✅ Streamlit page setup
# ----------------------------------------------------
st.set_page_config(page_title="🤖 IntelliChat Gemini (Groq + Gemini RAG)", page_icon="📚", layout="wide")
st.title("🤖 IntelliChat Gemini - PDF Chat Assistant")
st.write("Upload a PDF and ask questions — the app will use either Groq or Gemini API automatically!")

# ----------------------------------------------------
# ✅ Session state initialization
# ----------------------------------------------------
if "messages" not in st.session_state:
    st.session_state["messages"] = []
if "pdf_text" not in st.session_state:
    st.session_state["pdf_text"] = ""

# ----------------------------------------------------
# ✅ Sidebar configuration
# ----------------------------------------------------
st.sidebar.header("⚙️ Configuration")
groq_api_key = st.sidebar.text_input("🔑 Enter your Groq API Key", type="password")
gemini_api_key = st.sidebar.text_input("🔑 Enter your Gemini API Key", type="password")

model_choice = st.sidebar.selectbox(
    "🧠 Choose a model (Groq models only)",
    [
        "mixtral-8x7b-32768",
        "llama-3.1-8b-instant",
        "gemma-7b-it",
        "llama-3.3-70b-versatile"
    ]
)

# ----------------------------------------------------
# ✅ PDF text extraction
# ----------------------------------------------------
def extract_pdf_text(pdf_file):
    pdf_reader = PdfReader(pdf_file)
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text() or ""
    return text.strip()

# ----------------------------------------------------
# ✅ Groq API query
# ----------------------------------------------------
def query_groq(api_key, model, prompt):
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}]
    }
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 200:
        data = response.json()
        return data["choices"][0]["message"]["content"]
    else:
        st.error(f"Groq API Error: {response.status_code} - {response.text}")
        return None

# ----------------------------------------------------
# ✅ Gemini API query
# ----------------------------------------------------
def query_gemini(api_key, prompt):
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        st.error(f"Gemini API Error: {e}")
        return None

# ----------------------------------------------------
# ✅ File uploader
# ----------------------------------------------------
uploaded_pdf = st.file_uploader("📄 Upload a PDF file", type=["pdf"])

if uploaded_pdf:
    st.success("✅ PDF uploaded successfully!")
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
        temp_file.write(uploaded_pdf.read())
        temp_file_path = temp_file.name

    pdf_text = extract_pdf_text(temp_file_path)
    st.session_state["pdf_text"] = pdf_text

    with st.expander("📘 View Extracted PDF Text"):
        st.text_area("Extracted Text", pdf_text[:5000], height=300)

# ----------------------------------------------------
# ✅ Question input
# ----------------------------------------------------
st.subheader("💬 Ask a question about your PDF")
question = st.text_input("Type your question here:")

if st.button("🔍 Get Answer"):
    if not groq_api_key and not gemini_api_key:
        st.error("Please enter at least one API key (Groq or Gemini) in the sidebar.")
    elif not uploaded_pdf:
        st.error("Please upload a PDF first.")
    elif not question.strip():
        st.error("Please enter a valid question.")
    else:
        context = st.session_state["pdf_text"][:8000]  # limit context for tokens
        full_prompt = f"Answer based on the following PDF content:\n\n{context}\n\nQuestion: {question}"

        # 🧠 Auto-select API
        if groq_api_key:
            answer = query_groq(groq_api_key, model_choice, full_prompt)
        elif gemini_api_key:
            answer = query_gemini(gemini_api_key, full_prompt)
        else:
            st.error("Please enter at least one API key.")
            answer = None

        if answer:
            st.session_state["messages"].append({"question": question, "answer": answer})
            st.success("✅ Answer received!")
            st.write(answer)

# ----------------------------------------------------
# ✅ Chat history
# ----------------------------------------------------
if st.session_state["messages"]:
    st.subheader("🧾 Chat History")
    for i, chat in enumerate(st.session_state["messages"], 1):
        st.markdown(f"**Q{i}:** {chat['question']}")
        st.markdown(f"**A{i}:** {chat['answer']}")
        st.markdown("---")
