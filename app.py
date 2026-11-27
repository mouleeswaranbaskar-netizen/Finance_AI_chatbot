import streamlit as st
import time
from google import genai

# Page configuration
st.set_page_config(
    page_title="Finance AI Assistant",
    page_icon="💰",
    layout="centered"
)

# App title
st.title("💰 Finance AI Assistant")
st.write("Ask me anything about personal finance!")

# Get Gemini API key from Streamlit Secrets
api_key = st.secrets.get("GEMINI_API_KEY", "")

if not api_key:
    st.error("Please configure your Gemini API key in Streamlit Secrets.")
    st.stop()

# Gemini client
client = genai.Client(api_key=api_key)

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
prompt = st.chat_input("Ask your finance question...")

if prompt:

    # Display user message
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            answer = ""

            for attempt in range(3):
                try:
                    response = client.models.generate_content(
                        model="gemini-3.8-flash",
                        contents=(
                            "You are a helpful personal finance assistant. "
                            "Give clear, beginner-friendly financial guidance. "
                            "Focus on India and use INR when relevant. "
                            "Explain risks and avoid guaranteeing returns. "
                            "User question: " + prompt
                        )
                    )

                    answer = response.text or "No response received."
                    break

                except Exception as e:

                    error_text = str(e).upper()

                    if (
                        "503" in error_text
                        or "UNAVAILABLE" in error_text
                    ):

                        if attempt < 2:
                            time.sleep(2 ** (attempt + 1))
                            continue

                        answer = (
                            "Gemini is temporarily experiencing high demand. "
                            "Please try again after a few minutes."
                        )

                    else:
                        answer = f"Error: {e}"

                    break

        st.markdown(answer)

    # Save assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })
