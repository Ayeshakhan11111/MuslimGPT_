import streamlit as st
import requests
from tinydb import TinyDB, Query
from dotenv import load_dotenv
import os, uuid

# 1. LOAD ENV
load_dotenv()

# 2. SETUP DATABASE
db_path = '/tmp/chat_db.json' if os.name != 'nt' else 'chat_db.json'
db = TinyDB(db_path)
Chat = Query()

st.set_page_config(page_title="MuslimGPT", page_icon="🌙", layout="wide")

# 3. SESSION STATE
if "chat_id" not in st.session_state:
    st.session_state.chat_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = []

# 4. SIDEBAR
with st.sidebar:
    st.markdown("<h2 style='text-align:center;'>MuslimGPT</h2>", unsafe_allow_html=True)
    if st.button("New Chat", use_container_width=True):
        st.session_state.chat_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.rerun()

    # 🔽 Model selector
    model_choice = st.selectbox("Choose model", ["gemma:2b", "gemma:9b", "mistral", "phi3"])

    search_query = st.text_input("", placeholder="Search chats...")
    all_chats = db.all()
    unique_sessions = {c['chat_id']: c.get('title', 'New Chat') for c in all_chats if 'chat_id' in c}

    filtered_sessions = {
        cid: title for cid, title in unique_sessions.items()
        if search_query.lower() in title.lower()
    } if search_query else unique_sessions

    for cid, title in reversed(list(filtered_sessions.items())):
        cols = st.columns([5, 1])
        with cols[0]:
            if st.button(f"{title[:30]}...", key=cid, use_container_width=True):
                st.session_state.chat_id = cid
                st.session_state.messages = [m for m in all_chats if m['chat_id'] == cid]
                st.rerun()
        with cols[1]:
            if st.button("✕", key=f"del_{cid}"):
                db.remove(Query().chat_id == cid)
                st.rerun()

# 5. THEME & CSS
st.markdown("""
<style>
.stApp { background-color: #0f1115 !important; color: #e3e3e3 !important; }
[data-testid="stSidebar"] { background: #131314 !important; border-right: 1px solid #2c2d2f; }
</style>
""", unsafe_allow_html=True)

# 6. OLLAMA QUERY FUNCTION
def query_ollama(prompt, history, model):
    messages = [
        {"role": "system", "content": "You are MuslimGPT. Answer concisely, respectfully, and only using Sahih Islamic sources."}
    ]
    for m in history:
        messages.append({"role": m["role"], "content": m["content"]})
    messages.append({"role": "user", "content": prompt})

    url = "http://localhost:11434/v1/chat/completions"
    try:
        response = requests.post(url, json={
            "model": model,
            "messages": messages
        })
        data = response.json()
        if "message" in data:
            return data["message"]["content"]
        elif "choices" in data and data["choices"]:
            return data["choices"][0]["message"]["content"]
        else:
            raise RuntimeError("Unexpected response format from Ollama")
    except Exception as e:
        raise RuntimeError(f"Could not connect to Ollama: {e}")

# 7. CHAT LOGIC
st.markdown("<h1 style='text-align:center;'>Ask MuslimGPT</h1>", unsafe_allow_html=True)

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask an Islamic question..."):
    is_new_chat = len(st.session_state.messages) == 0
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            full_response = query_ollama(prompt, st.session_state.messages, model_choice)
        except Exception as e:
            st.error(str(e))
            full_response = "⚠️ Could not connect to Ollama."

        st.markdown(full_response)

        chat_title = prompt if is_new_chat else st.session_state.messages[0]['content']
        db.insert({'chat_id': st.session_state.chat_id, 'title': chat_title, 'role': 'user', 'content': prompt})
        db.insert({'chat_id': st.session_state.chat_id, 'title': chat_title, 'role': 'assistant', 'content': full_response})
        st.session_state.messages.append({"role": "assistant", "content": full_response})