import streamlit as st
import os
import requests
from dotenv import load_dotenv

# Local development support
load_dotenv()

st.set_page_config(
    page_title="AI Chatbot",
    page_icon="😏",
    layout="centered",
)

# -------------------------
# Session State
# -------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# -------------------------
# LLM Call
# -------------------------
def chat(messages):
    account_id = (
        os.getenv("CF_ACCOUNT_ID")
        or st.secrets.get("CF_ACCOUNT_ID")
    )

    api_token = (
        os.getenv("CF_API_TOKEN")
        or st.secrets.get("CF_API_TOKEN")
    )

    if not account_id:
        raise ValueError("CF_ACCOUNT_ID not configured")

    if not api_token:
        raise ValueError("CF_API_TOKEN not configured")

    url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/@cf/meta/llama-3.1-8b-instruct"

    response = requests.post(
        url,
        headers={
            "Authorization": f"Bearer {api_token}",
            "Content-Type": "application/json",
        },
        json={"messages": messages},
        timeout=60,
    )

    response.raise_for_status()

    data = response.json()

    if not data.get("success", True):
        raise Exception(str(data))

    try:
        return data["result"]["response"]
    except Exception:
        raise Exception(f"Unexpected Cloudflare response: {data}")

# -------------------------
# Sidebar
# -------------------------
with st.sidebar:
    st.title("😏 AI Chatbot")
    st.markdown("Powered by **Llama 3.1 8B** via Cloudflare Workers AI")
    st.markdown("---")

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    if st.session_state.messages:
        chat_text = "\n\n".join(
            f"{m['role'].upper()}:\n{m['content']}"
            for m in st.session_state.messages
        )

        st.download_button(
            label="⬇️ Download Chat",
            data=chat_text,
            file_name="chat_history.txt",
            mime="text/plain",
            use_container_width=True,
        )

    st.markdown("---")
    st.caption("Built with Streamlit + Cloudflare Workers AI")

# -------------------------
# Main UI
# -------------------------
st.title("😏 AI Chatbot")
st.caption("Ask me anything!")

# -------------------------
# Display History
# -------------------------
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# -------------------------
# User Input
# -------------------------
user_input = st.chat_input("Type your message...")

if user_input:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_input,
        }
    )

    with st.chat_message("user"):
        st.markdown(user_input)

    try:
        with st.spinner("Thinking..."):

            api_messages = [
                {
                    "role": "system",
                    "content": (
                        "You are a helpful, friendly AI assistant. "
                        "Answer clearly and completely."
                    ),
                }
            ] + [
                {
                    "role": m["role"],
                    "content": m["content"],
                }
                for m in st.session_state.messages
            ]

            answer = chat(api_messages)

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer,
            }
        )

        with st.chat_message("assistant"):
            st.markdown(answer)

    except Exception as e:
        st.error(f"Error: {str(e)}")