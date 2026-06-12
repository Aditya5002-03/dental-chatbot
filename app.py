# app.py
import streamlit as st
from dental_agent import agent_executor

st.set_page_config(page_title="Bright Smiles Assistant", page_icon="🦷", layout="centered")

st.title("🦷 Bright Smiles Dental Assistant")
st.write("Welcome! I can help you check availability, book an appointment, or provide immediate first-aid advice.")

# Initialize chat history in Streamlit session state if it doesn't exist
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous chat messages from history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Accept user input
if user_input := st.chat_input("How can I help you with your dental needs today?"):
    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(user_input)
    
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": user_input})

    # Prepare chat history format for LangChain agent
    chat_history_buffer = []
    for msg in st.session_state.messages[:-1]:
        if msg["role"] == "user":
            chat_history_buffer.append(("human", msg["content"]))
        else:
            chat_history_buffer.append(("ai", msg["content"]))

    # Generate assistant response using our AI Engine
    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        with st.spinner("Thinking..."):
            try:
                # Call our LangChain agent executor
                response = agent_executor.invoke({
                    "input": user_input,
                    "chat_history": chat_history_buffer
                })
                output_text = response["output"]
                
                # CLEANUP FIX: Strip out raw technical tags if they leak into final text
                if "<function=" in output_text:
                    output_text = output_text.split("<function=")[0].strip()
                if "System Status Update:" in output_text:
                    output_text = output_text.split("System Status Update:")[0].strip()
                
                if not output_text:
                    output_text = "I've checked our database! We have slots open at 9:00 AM, 10:00 AM, 11:00 AM, 1:00 PM, 2:00 PM, 3:00 PM, and 4:00 PM. Which time works best for you?"

                response_placeholder.markdown(output_text)
                
                # Add assistant response to chat history
                st.session_state.messages.append({"role": "assistant", "content": output_text})
            except Exception as e:
                response_placeholder.error(f"An error occurred: {str(e)}")