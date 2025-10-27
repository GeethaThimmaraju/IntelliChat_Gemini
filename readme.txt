🤖 IntelliChat Gemini

AI Chatbot using RAG + Gemini/Groq API

Upload PDFs and ask smart, context-aware questions — powered by Retrieval-Augmented Generation (RAG) and real LLMs like Gemini or Groq.

🚀 Features

📄 Upload PDFs & extract text

🧠 Ask any question from the document

🔍 Uses Gemini or Groq LLMs

💾 Stores text chunks using ChromaDB

🎨 Built with Streamlit for an easy UI

⚙️ Setup
git clone https://github.com/GeethaThimmaraju/IntelliChat_Gemini.git
cd IntelliChat_Gemini
pip install -r requirements.txt
streamlit run app.py

🔑 API Keys

Add your keys in .env or directly in the app sidebar:

GEMINI_API_KEY=your_gemini_key
GROQ_API_KEY=your_groq_key

📁 Files
app.py        → Streamlit UI  
utils.py      → Helper functions (LLM + embedding logic)  
ingest.py     → PDF text & vector store builder  
requirements.txt
Screenshots of UI

💬 Example

Upload a PDF and ask:

“Summarize this paper.”
“What are the key findings?”
“Who are the authors?”