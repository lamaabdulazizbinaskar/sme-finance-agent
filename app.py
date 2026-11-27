import streamlit as st
from agent import run_agent

st.title("SME Trade Finance Assistant")
st.caption("Bank-ready financing summaries for Saudi SMEs")

# Save the chat messages so they stay on the screen
if "messages" not in st.session_state:
    st.session_state.messages = []

# Show the old messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Box where the user writes the question
question = st.chat_input("Ask about a company...")

if question:
    # Show the user's question
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    # Run the agent and show its answer
    with st.chat_message("assistant"):
        with st.spinner("The agent is working..."):
            try:
                answer = run_agent(question)
            except Exception:
                answer = "Sorry, the service is busy right now. Please try again in a minute."
        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})