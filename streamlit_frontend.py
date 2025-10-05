import streamlit as st
from langgraph_backend import chatbot,retrieve_all_threads
from langchain_core.messages import HumanMessage
import uuid





###########utility function to generate unique ids###########

def generate_thread_id():
    thread_id = uuid.uuid4()
    return thread_id

def reset_chat():
    thread_id = generate_thread_id()
    st.session_state['thread_id']=thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []

def add_thread(thread_id):
    if thread_id not in st.session_state['chat_thread']:
        st.session_state['chat_thread'].append(thread_id)
        st.session_state["chat_names"][thread_id] = "Chat"

def load_conversation(thread_id):
       state = chatbot.get_state(config={'configurable': {'thread_id': thread_id}})
    # Check if messages key exists in state values, return empty list if not
       return state.values.get('messages', [])
####################Sessions####################

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if "thread_id" not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if "chat_thread" not in st.session_state:
    st.session_state['chat_thread']= retrieve_all_threads()

if "chat_names" not in st.session_state:
    st.session_state["chat_names"] = {}


add_thread(st.session_state['thread_id'])

####################STREAMLIT sidebar####################

st.sidebar.title('Langgraph ChatBot')

if st.sidebar.button("NEW CHAT"):
    reset_chat()

st.sidebar.header("My Conversations")

for thread_id in st.session_state['chat_thread'][::-1]:
    name = st.session_state["chat_names"].get(thread_id, "Chat")  
    if st.sidebar.button(name,key=str(thread_id)):
        st.session_state['thread_id']=thread_id
        messages = load_conversation(thread_id)

        temp_messages = []
        for msg in messages:
            if isinstance(msg,HumanMessage):
                role = 'user'

            else:
                role = 'assistant'

            temp_messages.append({'role': role, 'content': msg.content})
        st.session_state['message_history'] = temp_messages   

############################################################

for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

user_input = st.chat_input('Type here')

if user_input:

    
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.text(user_input)

     # Give this thread a name if not already named
    # Give this thread a name if still default
    if st.session_state["chat_names"].get(st.session_state['thread_id']) == "Chat":
       st.session_state["chat_names"][st.session_state['thread_id']] = user_input[:30] + "..."

    CONFIG = {'configurable': {'thread_id': st.session_state['thread_id']}}

    
    with st.chat_message('assistant'):

        ai_message = st.write_stream(
            message_chunk.content for message_chunk, metadata in chatbot.stream(
                {'messages': [HumanMessage(content=user_input)]},
                config= CONFIG,
                stream_mode= 'messages'
            )
        )

    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})