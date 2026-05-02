import os
import streamlit as st
from typing import TypedDict
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.tools.tavily_search import TavilySearchResults
from langgraph.graph import START, StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.prebuilt import create_react_agent

# --- UI Configuration ---
st.set_page_config(
    page_title="Multi-Agent AI Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for a high-end look
st.markdown("""
<style>
    .stChatFloatingInputContainer { padding-bottom: 20px; }
    .agent-badge {
        display: inline-block;
        padding: 0.2em 0.6em;
        font-size: 0.8em;
        font-weight: 700;
        color: white;
        background-color: #4CAF50;
        border-radius: 4px;
        margin-bottom: 10px;
    }
    .coding-badge { background-color: #2196F3; }
    .search-badge { background-color: #FF9800; }
    .chat-badge { background-color: #9C27B0; }
</style>
""", unsafe_allow_html=True)

# --- State Definition ---
class State(TypedDict):
    input: str
    output: str
    route: str

# --- Graph Building Function ---
def build_graph(google_key: str, tavily_key: str):
    os.environ["GOOGLE_API_KEY"] = google_key
    os.environ["TAVILY_API_KEY"] = tavily_key
    
    model = ChatGoogleGenerativeAI(
        model="gemini-3-flash-preview",
        temperature=0.7,
        max_retries=2,
    )

    search_tool = TavilySearchResults(max_results=3)
    tools = [search_tool]
    search_react_agent = create_react_agent(model, tools)

    def chat_agent(state: State):
        messages = [
            SystemMessage(content="You are a helpful assistant"),
            HumanMessage(content=state["input"])
        ]
        response = model.invoke(messages)
        return {"output": response.text}

    def coding_agent(state: State):
        messages = [
            SystemMessage(content="You are a Python Expert with 5 years experience, helpful in fixing errors"),
            HumanMessage(content=state["input"])
        ]
        response = model.invoke(messages)
        return {"output": response.text}

    def search_agent(state: State):
        agent_state = search_react_agent.invoke({
            "messages": [HumanMessage(content=state["input"])]
        })
        return {"output": agent_state["messages"][-1].text}

    def router(state: State):
        text = state["input"].lower()
        if "code" in text or "error" in text:
            return {"route": "coding"}
        elif "search" in text:
            return {"route": "search"}
        else:
            return {"route": "chat"}
        
    def route_decision(state: State):
        return state["route"]

    builder = StateGraph(State)

    builder.add_node("router", router)
    builder.add_node("chat", chat_agent)
    builder.add_node("coding", coding_agent)
    builder.add_node("search", search_agent)

    builder.add_edge(START, "router")
    builder.add_conditional_edges(
        "router", route_decision,
        {
            "chat": "chat",
            "coding": "coding",
            "search": "search"
        }
    )
    builder.add_edge("chat", END)
    builder.add_edge("coding", END)
    builder.add_edge("search", END)

    memory = MemorySaver()
    return builder.compile(checkpointer=memory)


# --- Application UI ---
st.title("🤖 Intelligent Multi-Agent System")
st.markdown("An autonomous routing system utilizing **LangGraph**, **Gemini 3 Flash**, and **Tavily Search**.")

# Sidebar for configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    google_api_key = st.text_input("Google API Key", type="password", placeholder="AIzaSy...")
    tavily_api_key = st.text_input("Tavily API Key", type="password", placeholder="tvly-...")
    
    st.divider()
    st.markdown("### How it works:")
    st.markdown("- **Code/Error**: Routes to Expert Python Agent 🐍")
    st.markdown("- **Search**: Routes to Web Search Agent 🌐")
    st.markdown("- **Other**: Routes to General Chat Agent 💬")

# Initialize session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message["role"] == "assistant" and "route" in message:
            badge_class = f"{message['route']}-badge"
            st.markdown(f'<div class="agent-badge {badge_class}">Handled by: {message["route"].title()} Agent</div>', unsafe_allow_html=True)
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Ask a question, request code, or tell me to search..."):
    
    # Validation check
    if not google_api_key or not tavily_api_key:
        st.error("⚠️ Please enter both Google and Tavily API keys in the sidebar to continue.")
        st.stop()

    # Add user message to state and display
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Initialize graph if not already in state
    if "graph" not in st.session_state:
        st.session_state.graph = build_graph(google_api_key, tavily_api_key)

    # Generate response
    with st.chat_message("assistant"):
        with st.spinner("Analyzing and routing query..."):
            config = {"configurable": {"thread_id": "streamlit_session_1"}}
            
            # Invoke the graph
            result = st.session_state.graph.invoke({"input": prompt}, config=config)
            
            output_text = result["output"]
            route_taken = result.get("route", "chat")
            
            # Display agent badge
            badge_class = f"{route_taken}-badge"
            st.markdown(f'<div class="agent-badge {badge_class}">Handled by: {route_taken.title()} Agent</div>', unsafe_allow_html=True)
            
            # Display response
            st.markdown(output_text)
            
            # Save to history
            st.session_state.messages.append({
                "role": "assistant", 
                "content": output_text,
                "route": route_taken
            })