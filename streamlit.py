import os
import uuid
from dotenv import load_dotenv
import streamlit as st
from langchain_core.messages import HumanMessage

load_dotenv()

try:
    if not os.getenv("GROQ_API_KEY"):
        os.environ["GROQ_API_KEY"] = st.secrets.get("GROQ_API_KEY", "")
except Exception:
    pass

from chatbot_graph import chatbot

# --- Session Setup ---
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = []

if 'thread_names' not in st.session_state:
    st.session_state['thread_names'] = {}

if 'editing_name' not in st.session_state:
    st.session_state['editing_name'] = False

def generate_thread_id():
    return str(uuid.uuid4())

# Set initial thread_id if it doesn't exist
if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

# --- Utility Functions ---
def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)
        st.session_state['thread_names'][thread_id] = "New Chat"

def reset_conversation():
    new_thread_id = generate_thread_id()
    st.session_state['message_history'] = []
    add_thread(new_thread_id)
    st.session_state['thread_id'] = new_thread_id
    st.session_state['editing_name'] = False

def load_conversation(thread_id):
    state = chatbot.get_state(config={'configurable': {'thread_id': thread_id}})
    return state.values.get('messages', [])

# Initialize the current thread
CONFIG = {'configurable': {'thread_id': st.session_state["thread_id"]}}
add_thread(st.session_state['thread_id'])

# --- Sidebar Setup ---
st.sidebar.title("LangGraph Chatbot")

if st.sidebar.button("New Chat", use_container_width=True):
    reset_conversation()
    st.rerun()

st.sidebar.header("Conversation History")

# --- Inline Name Editor UI ---
current_thread = st.session_state['thread_id']
current_name = st.session_state['thread_names'].get(current_thread, "New Chat")

col1, col2 = st.sidebar.columns([3, 1])
col1.write(f"Active: **{current_name}**")

if col2.button("✏️", help="Edit current chat name"):
    st.session_state['editing_name'] = not st.session_state['editing_name']
    st.rerun()

if st.session_state['editing_name']:
    new_name_input = st.sidebar.text_input(
        "Rename active chat:", 
        value=current_name, 
        key="rename_input_field"
    )
    if st.sidebar.button("Save Name", use_container_width=True):
        if new_name_input.strip():
            st.session_state['thread_names'][current_thread] = new_name_input.strip()
        st.session_state['editing_name'] = False  
        st.rerun()

st.sidebar.markdown("---")

# Generate navigation buttons for history
for thread_id in st.session_state['chat_threads'][::-1]:
    thread_name = st.session_state['thread_names'].get(thread_id, "New Chat")
    
    if st.sidebar.button(thread_name, key=thread_id, use_container_width=True):
        st.session_state['thread_id'] = thread_id
        st.session_state['editing_name'] = False 
        
        messages = load_conversation(thread_id)
        temp_messages = []
        for msg in messages:
            if isinstance(msg, HumanMessage):
                role = 'user'
            else:
                role = 'assistant'
            temp_messages.append({'role': role, 'content': msg.content})

        st.session_state['message_history'] = temp_messages
        st.rerun()

# --- Main Chat UI ---
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

user_input = st.chat_input('Type here')

if user_input:
    current_thread = st.session_state['thread_id']
    
    # 1. SMART AI TITLE GENERATION (Triggers only if name is still "New Chat")
    if st.session_state['thread_names'].get(current_thread) == "New Chat":
        try:
            title_prompt = f"Generate a short, 3-5 word title for a chat that starts with this message. Do not use quotes, prefixes, or punctuation. Message: {user_input}"
            
            # Request clean snippet from graph in a isolated temporary thread context
            title_response = chatbot.invoke(
                {'messages': [HumanMessage(content=title_prompt)]},
                config={'configurable': {'thread_id': f"title_generation_{current_thread}"}}
            )
            
            # Safely extract text string across variations of LangGraph/LangChain returns
            if hasattr(title_response, 'messages') and title_response.messages:
                new_title = title_response.messages[-1].content.strip()
            elif isinstance(title_response, dict) and 'messages' in title_response:
                new_title = title_response['messages'][-1].content.strip()
            else:
                new_title = getattr(title_response, 'content', str(title_response)).strip()
                
            if not new_title or len(new_title) > 40:
                new_title = user_input[:25] + "..."
                
        except Exception:
            new_title = user_input[:25] + "..."
            
        st.session_state['thread_names'][current_thread] = new_title

    # 2. Append User Input to state & show
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.text(user_input)

    # 3. Stream back LLM output
    with st.chat_message('assistant'):
        current_config = {'configurable': {'thread_id': st.session_state["thread_id"]}}
        
        ai_message = st.write_stream(
            message_chunk.content for message_chunk, metadata in chatbot.stream(
                {'messages': [HumanMessage(content=user_input)]},
                config=current_config,
                stream_mode='messages'
            )
        )

    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})
    st.rerun()