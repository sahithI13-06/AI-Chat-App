import streamlit as st
import requests

API_URL = "https://ai-chat-backend-wpof.onrender.com"

st.set_page_config(
    page_title="AI Chat",
    page_icon="🤖",
    layout="wide"
)

# -----------------------------
# Session State
# -----------------------------
if "thread_id" not in st.session_state:
    st.session_state.thread_id = None

if "messages" not in st.session_state:
    st.session_state.messages = []

# -----------------------------
# Backend Helpers
# -----------------------------
def get_threads():
    try:
        response = requests.get(f"{API_URL}/threads")
        if response.status_code == 200:
            return response.json()
    except:
        pass
    return []


def create_thread():
    response = requests.post(
        f"{API_URL}/threads",
        json={
            "title": "New Chat"
        }
    )

    return response.json()


def load_messages(thread_id):
    response = requests.get(
        f"{API_URL}/threads/{thread_id}"
    )

    if response.status_code == 200:
        return response.json()["messages"]

    return []


def send_message(thread_id, message):
    response = requests.post(
        f"{API_URL}/chat",
        json={
            "thread_id": thread_id,
            "message": message
        }
    )

    if response.status_code == 200:
        return response.json()["response"]

    return "Error contacting AI."


# -----------------------------
# Sidebar
# -----------------------------
st.sidebar.title("💬 AI Chats")

if st.sidebar.button("➕ New Chat", use_container_width=True):

    thread = create_thread()

    st.session_state.thread_id = thread["id"]
    st.session_state.messages = []

    st.rerun()


threads = get_threads()

for thread in threads:

    if st.sidebar.button(
        thread["title"],
        key=f"thread_{thread['id']}",
        use_container_width=True
    ):

        st.session_state.thread_id = thread["id"]
        st.session_state.messages = load_messages(
            thread["id"]
        )

        st.rerun()


# -----------------------------
# Main Title
# -----------------------------
st.title("🤖 AI Chat Assistant")

if st.session_state.thread_id is None:

    st.info("Create a new chat from the sidebar.")

    st.stop()


# -----------------------------
# Show Previous Messages
# -----------------------------
for msg in st.session_state.messages:

    with st.chat_message(msg["role"]):

        st.markdown(msg["content"])
# -----------------------------
# Chat Input
# -----------------------------
user_input = st.chat_input("Type your message...")

if user_input:

    # Display user message
    with st.chat_message("user"):
        st.markdown(user_input)

    # Save locally
    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_input
        }
    )

    # AI response
    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            ai_response = send_message(
                st.session_state.thread_id,
                user_input
            )

            st.markdown(ai_response)

    # Save locally
    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": ai_response
        }
    )

    st.rerun()