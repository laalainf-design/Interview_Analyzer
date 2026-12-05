import os
import threading
import time

import uvicorn
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
st.set_page_config(page_title="Interview Analyzer", page_icon="🎤")
@st.cache_resource
def start_backend():
    """Run the FastAPI backend in a background thread, only once."""
    if not os.getenv("GROQ_API_KEY"):
        os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]

    from chat import app as api

    server = uvicorn.Server(uvicorn.Config(api, host="127.0.0.1", port=8000))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    while thread.is_alive() and not server.started:
        time.sleep(0.1)


start_backend()

def get_api_url():
    url = os.getenv("API_URL")
    if not url:
        try:
            url = st.secrets["API_URL"]
        except (KeyError, FileNotFoundError):
            url = "http://127.0.0.1:8000"
    return url.rstrip("/")


API_URL = get_api_url()


def ask_ai(history, config):
    """Send the interview to the backend. Return None if it fails."""
    try:
        response = requests.post(
            f"{API_URL}/reply",
            json={**config, "history": history},
            timeout=120,
        )
        response.raise_for_status()
        return response.json()["reply"]
    except requests.RequestException as e:
        detail = e.response.text if e.response is not None else str(e)
        st.error(f"Request failed: {detail}")
        return None


st.session_state.setdefault("messages", [])
st.session_state.setdefault("config", None)

st.title("🎤 Interview Analyzer")
st.caption("Practice job interviews and get instant AI feedback.")

with st.sidebar:
    st.header("Interview Settings")
    role = st.text_input("Job role", "Python Developer", max_chars=60)
    level = st.selectbox("Experience level", ["Intern", "Junior", "Mid-level", "Senior"])
    total = st.selectbox("Number of questions", [3, 5, 7])
    start = st.button("Start Interview", type="primary", use_container_width=True)
    st.caption("Do not share personal or confidential information.")

if start:
    if not role.strip():
        st.sidebar.warning("Please enter a job role.")
    else:
        config = {"role": role.strip(), "level": level, "total": total}
        history = [{"role": "user", "content": "Start the interview."}]
        with st.spinner("Preparing your interview. This may take a minute..."):
            reply = ask_ai(history, config)
        if reply:
            history.append({"role": "assistant", "content": reply})
            st.session_state.messages = history
            st.session_state.config = config

config = st.session_state.config
if not config:
    st.info("Choose your settings in the sidebar and click Start Interview.")
    st.stop()

# The first message is a hidden instruction, so it is not displayed
for message in st.session_state.messages[1:]:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

answered = (len(st.session_state.messages) - 2) // 2
st.progress(answered / config["total"], text=f"Answered {answered} of {config['total']}")

if answered < config["total"]:
    answer = st.chat_input("Type your answer...", max_chars=2000)
    if answer:
        with st.chat_message("user"):
            st.markdown(answer)
        history = st.session_state.messages + [{"role": "user", "content": answer}]
        with st.spinner("Analyzing your answer..."):
            reply = ask_ai(history, config)
        if reply:
            history.append({"role": "assistant", "content": reply})
            st.session_state.messages = history
            st.rerun()
else:
    st.success("Interview complete. Click Start Interview to try again.")
    st.download_button(
        "Download Final Report",
        st.session_state.messages[-1]["content"],
        file_name="interview_report.md",
    )