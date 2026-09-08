import os
import streamlit as st
import requests

# Base configuration with fallback order: st.secrets -> os.environ -> local default
DEFAULT_FLOW_ID = "3c01654a-5b1d-4610-ad32-68bed96d1918"
DEFAULT_LOCAL_URL = f"http://localhost:7860/api/v1/run/{DEFAULT_FLOW_ID}"

default_url = (
    st.secrets.get("LANGFLOW_URL")
    if hasattr(st, "secrets") and "LANGFLOW_URL" in st.secrets
    else os.getenv("LANGFLOW_URL", DEFAULT_LOCAL_URL)
)

default_api_key = (
    st.secrets.get("LANGFLOW_API_KEY")
    if hasattr(st, "secrets") and "LANGFLOW_API_KEY" in st.secrets
    else os.getenv("LANGFLOW_API_KEY", "")
)

st.set_page_config(
    page_title="Shadows of Eldoria RAG",
    page_icon="📖",
    layout="centered"
)

# Sidebar for settings
with st.sidebar:
    st.header("Configuration")
    langflow_url = st.text_input(
        "Langflow Endpoint URL",
        value=default_url,
        help="When deployed, enter your public ngrok or cloud Langflow URL here."
    )
    api_key = st.text_input(
        "Langflow API Key",
        value=default_api_key,
        type="password",
        help="Get this from Langflow: Profile Icon (top right) -> API Keys -> Create Key"
    )
    if not api_key:
        st.info("Since Langflow v1.5+, requests require an API key.\n\nGenerate one in Langflow: click your profile avatar (top right) → **API Keys** → **Create Key**.")

st.title("📖 Shadows of Eldoria Assistant")
st.caption("Powered by Langflow & Gemini")

# Initialize chat session history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display conversation history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

def ask_langflow(user_message: str, url: str, key: str) -> str:
    payload = {
        "input_value": user_message,
        "input_type": "chat",
        "output_type": "chat",
    }
    headers = {"Content-Type": "application/json"}
    if key.strip():
        headers["x-api-key"] = key.strip()

    # Ensure query parameters are properly appended
    request_url = f"{url}&stream=false" if "?" in url else f"{url}?stream=false"

    try:
        response = requests.post(
            request_url,
            json=payload,
            headers=headers,
            timeout=90,
        )
        response.raise_for_status()
        data = response.json()

        # Extract message text from Langflow agent output
        answer = (
            data.get("outputs", [{}])[0]
            .get("outputs", [{}])[0]
            .get("results", {})
            .get("message", {})
            .get("text", "")
        )
        return answer or "No response returned from the agent."

    except requests.exceptions.HTTPError as e:
        if response.status_code == 403:
            return "403 Forbidden: Langflow requires an API key. Please generate an API key in Langflow (top-right profile menu → API Keys) and paste it into the sidebar."
        return f"HTTP Error {response.status_code}: {response.text}"
    except requests.exceptions.ConnectionError:
        return f"Could not connect to Langflow at `{url}`. Make sure your Langflow server and ngrok tunnel are running."
    except Exception as e:
        return f"Error while contacting Langflow: {e}"

# Handle chat input
if prompt := st.chat_input("Ask anything about Shadows of Eldoria..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Searching the knowledge base..."):
            reply = ask_langflow(prompt, langflow_url, api_key)
            st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})
