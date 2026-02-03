import streamlit as st
import pdfplumber
import docx
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

st.set_page_config(page_title="ChatGPT Style Bot", layout="wide")

# CSS for ChatGPT input bar
st.markdown("""
<style>
.chat-container {
    display: flex;
    flex-direction: column;
    min-height: 300px;
    max-height: 70vh;
    border-radius: 8px;
    background: #fafafa;
    border: 1px solid #e6e6e6;
    padding: 10px;
}

.msg-area {
    flex-grow: 1;
    overflow-y: auto;
    padding: 10px;
    max-height: 60vh;
}

.input-bar {
    display: flex;
    align-items: center;
    gap: 8px;
    border: 1px solid #dcdcdc;
    border-radius: 50px;
    padding: 8px 15px;
    background: white;
    margin-top: 10px;
}
.input-text {
    flex: 1;
    border: none;
    outline: none;
    font-size: 15px;
}
.send-btn {
    background: black;
    color: white;
    border-radius: 50%;
    padding: 8px 10px;
    cursor: pointer;
}
.icon-btn {
    cursor: pointer;
    font-size: 20px;
}
.msg-user { text-align: right; margin: 8px 0; }
.msg-user p {
    display: inline-block; background: #d1e7ff;
    padding: 10px 14px; border-radius: 10px; max-width: 65%;
}
.msg-bot { text-align: left; margin: 8px 0; }
.msg-bot p {
    display: inline-block; background: #fff;
    border: 1px solid #dcdcdc; padding: 10px 14px; border-radius: 10px; max-width: 65%;
}
</style>
""", unsafe_allow_html=True)

st.title("🤖  Chatbot")

if "document_text" not in st.session_state:
    st.session_state.document_text = ""
if "messages" not in st.session_state:
    st.session_state.messages = []

st.markdown("<div class='chat-container'>", unsafe_allow_html=True)
st.markdown("<div class='msg-area'>", unsafe_allow_html=True)

# Display chat messages
for role, msg in st.session_state.messages:
    if role == "user":
        st.markdown(f"<div class='msg-user'><p>🧑 {msg}</p></div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='msg-bot'><p>🤖 {msg}</p></div>", unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)

# ---- Input Bar ----
col1, col2, col3, col4 = st.columns([0.6, 5, 0.6, 0.8])

with col1:
    upload_trigger = st.button("➕")

with col3:
    mic = st.button("🎤")

with col4:
    send = st.button("⬆")

with col2:
    user_text = st.text_input("Message", placeholder="Send a message…", label_visibility="collapsed")

# Handle upload if "+" clicked
if upload_trigger:
    uploaded_file = st.file_uploader("Upload file", type=["pdf", "docx", "txt"])
    if uploaded_file:
        # extract doc text
        def extract_text(file):
            text = ""
            if file.type == "application/pdf":
                with pdfplumber.open(file) as pdf:
                    for page in pdf.pages:
                        t = page.extract_text()
                        if t: text += t + "\n"
            elif file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                doc = docx.Document(file)
                for para in doc.paragraphs:
                    text += para.text + "\n"
            else:
                text = file.read().decode("utf-8", errors="ignore")
            return text

        st.session_state.document_text = extract_text(uploaded_file)
        st.success("📄 Document uploaded successfully!")

# Process send button
if send and user_text:
    st.session_state.messages.append(("user", user_text))
    if st.session_state.document_text:
        msgs = [
            {"role": "system", "content": "Answer only using document"},
            {"role": "system", "content": st.session_state.document_text},
            {"role": "user", "content": user_text},
        ]
    else:
        msgs = [
            {"role": "system", "content": "You are helpful assistant"},
            {"role": "user", "content": user_text},
        ]

    resp = client.chat.completions.create(model="gpt-4.1-mini", messages=msgs)
    st.session_state.messages.append(("bot", resp.choices[0].message.content))

st.markdown("</div>", unsafe_allow_html=True)
