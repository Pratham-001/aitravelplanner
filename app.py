import streamlit as st
import os
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessage
from agent import create_travel_graph

load_dotenv()

st.set_page_config(page_title="Agentic Travel Planner", page_icon="✈️", layout="wide")
st.title("🌍 Agentic AI Travel Planner")

with st.sidebar:
    st.header("🔑 API Credentials")
    
    default_google = os.getenv("GOOGLE_API_KEY") if os.getenv("GOOGLE_API_KEY") else ""
    default_tavily = os.getenv("TAVILY_API_KEY") if os.getenv("TAVILY_API_KEY") else ""

    google_key = st.text_input("Google API Key", value=default_google, type="password")
    tavily_key = st.text_input("Tavily API Key", value=default_tavily, type="password")

    st.divider()
    
    st.header("📝 Trip Details")
    origin = st.text_input("Origin", "London")
    destination = st.text_input("Destination", "Paris")
    
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date")
    with col2:
        end_date = st.date_input("End Date")
        
    budget = st.number_input("Budget", 1000, 50000, 2000)
    currency = st.selectbox("Currency", ["USD", "EUR", "INR"])

if "messages" not in st.session_state:
    st.session_state.messages = []
if "travel_context" not in st.session_state:
    st.session_state.travel_context = ""

for msg in st.session_state.messages:
    if isinstance(msg, HumanMessage):
        with st.chat_message("user"):
            st.markdown(msg.content)
    elif isinstance(msg, AIMessage):
        with st.chat_message("assistant"):
            st.markdown(msg.content)

input_text = st.chat_input("Refine your plan (e.g., 'Find cheaper hotels')")
generate_btn = st.sidebar.button("🚀 Generate Itinerary")

if generate_btn or input_text:
    
    if not google_key or not tavily_key:
        st.error("Please provide API Keys in the sidebar or .env file.")
        st.stop()

    if generate_btn:
        prompt_content = (
            f"Plan a trip from {origin} to {destination} from {start_date} to {end_date}. "
            f"Budget: {budget} {currency}. "
            f"Focus on the 'Day-by-Day Itinerary' section."
        )
        st.session_state.travel_context = prompt_content
        st.session_state.messages = [HumanMessage(content=prompt_content)]
    else:
        prompt_content = input_text
        st.session_state.messages.append(HumanMessage(content=prompt_content))

    if not generate_btn:
        with st.chat_message("user"):
            st.markdown(prompt_content)

    with st.chat_message("assistant"):
        with st.spinner("Agent is planning your trip..."):
            
            app = create_travel_graph(google_key, tavily_key)
            
            inputs = {
                "messages": st.session_state.messages,
                "user_request": st.session_state.travel_context
            }
            
            result = app.invoke(inputs)
            
            final_msg = result["messages"][-1]
            st.markdown(final_msg.content)
            
            st.session_state.messages = result["messages"]