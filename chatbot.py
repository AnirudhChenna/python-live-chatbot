import streamlit as st
import anthropic
import os

# Page configuration
st.set_page_config(
    page_title="AI Chatbot",
    page_icon="🤖",
    layout="centered"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(to bottom right, #EBF4FF, #E0E7FF);
    }
    .chat-message {
        padding: 1.5rem;
        border-radius: 1rem;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
    }
    .user-message {
        background-color: #4F46E5;
        color: white;
        margin-left: 20%;
    }
    .assistant-message {
        background-color: white;
        color: #1F2937;
        margin-right: 20%;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    </style>
    """, unsafe_allow_html=True)

# Initialize session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hi! I'm your AI assistant. How can I help you today?"}
    ]

# Header
st.title("🤖 AI Chatbot")
st.markdown("---")

# Display chat messages
for message in st.session_state.messages:
    if message["role"] == "user":
        st.markdown(f"""
        <div class="chat-message user-message">
            <strong>👤 You</strong>
            <p style="margin-top: 0.5rem;">{message["content"]}</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="chat-message assistant-message">
            <strong>🤖 Assistant</strong>
            <p style="margin-top: 0.5rem;">{message["content"]}</p>
        </div>
        """, unsafe_allow_html=True)

# Chat input
user_input = st.chat_input("Type your message here...")

if user_input:
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Display user message immediately
    st.markdown(f"""
    <div class="chat-message user-message">
        <strong>👤 You</strong>
        <p style="margin-top: 0.5rem;">{user_input}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Get API key from environment or Streamlit secrets
    try:
        api_key = os.environ.get("ANTHROPIC_API_KEY") or st.secrets.get("ANTHROPIC_API_KEY")
        
        # Initialize Anthropic client
        client = anthropic.Anthropic(api_key=api_key)
        
        # Show thinking indicator
        with st.spinner("🤔 Thinking..."):
            # Make API call
            response = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1000,
                messages=[
                    {"role": msg["role"], "content": msg["content"]} 
                    for msg in st.session_state.messages
                ]
            )
        
        # Extract assistant's response
        assistant_message = response.content[0].text
        
        # Add assistant message to chat history
        st.session_state.messages.append({"role": "assistant", "content": assistant_message})
        
        # Rerun to display new message
        st.rerun()
        
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")
        st.info("💡 Make sure to set your ANTHROPIC_API_KEY environment variable or add it to Streamlit secrets.")

# Sidebar with instructions
with st.sidebar:
    st.header("📖 Instructions")
    st.markdown("""
    **How to use:**
    1. Type your message in the input box
    2. Press Enter to send
    3. The AI will respond in real-time
    
    **Setup:**
    - Set `ANTHROPIC_API_KEY` as environment variable
    - Or add to `.streamlit/secrets.toml`:
      ```
      ANTHROPIC_API_KEY = "your-key-here"
      ```
    """)
    
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = [
            {"role": "assistant", "content": "Hi! I'm your AI assistant. How can I help you today?"}
        ]
        st.rerun()
    
    st.markdown("---")
    st.markdown("**Stats:**")
    st.metric("Messages", len(st.session_state.messages))