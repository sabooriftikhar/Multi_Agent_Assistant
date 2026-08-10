# 🤖 Multi-Agent AI Assistant

> An intelligent multi-agent AI system built with **LangGraph**, **LangChain**, **Google Gemini**, and **Tavily Search**, capable of routing user queries to specialized AI agents for general conversation, coding assistance, and web search.

![Python](https://img.shields.io/badge/Python-3.x-blue)
![LangGraph](https://img.shields.io/badge/LangGraph-Agentic%20AI-orange)
![LangChain](https://img.shields.io/badge/LangChain-Framework-green)
![Gemini](https://img.shields.io/badge/Google%20Gemini-LLM-4285F4)
![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B)
![Tavily](https://img.shields.io/badge/Tavily-Web%20Search-black)

## Overview

This project is a **Multi-Agent AI Assistant** that uses an intelligent routing architecture to determine which specialized AI agent should handle a user's request.

Instead of sending every query to the same AI model, the system analyzes the user's input and routes it to the most appropriate agent:

- 💬 **Chat Agent** — handles general questions and conversations
- 🐍 **Coding Agent** — specializes in Python questions and error fixing
- 🌐 **Search Agent** — performs web searches using Tavily

The application is built with **LangGraph** to define and orchestrate the agent workflow, while **Google Gemini** provides the underlying language model capabilities.

---

## ✨ Features

- 🤖 Multi-agent AI architecture
- 🧠 Intelligent query routing
- 💬 General-purpose conversational agent
- 🐍 Specialized Python coding agent
- 🌐 Web search agent powered by Tavily
- 🔗 LangGraph-based agent orchestration
- 🧰 LangChain tool integration
- 🔍 ReAct agent for web search
- 🧠 Conversation memory using LangGraph `MemorySaver`
- 🔐 API key configuration through Streamlit sidebar
- 💻 Interactive Streamlit chat interface
- 🏷️ Displays which agent handled each request

---

# 🏗️ System Architecture

The application follows a router-based multi-agent architecture.

```text
                         ┌─────────────────┐
                         │   User Query    │
                         └────────┬────────┘
                                  │
                                  ▼
                         ┌─────────────────┐
                         │  Router Agent   │
                         │                 │
                         │ Analyze Query   │
                         └────────┬────────┘
                                  │
                ┌─────────────────┼─────────────────┐
                │                 │                 │
                ▼                 ▼                 ▼
        ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
        │ Chat Agent   │  │ Coding Agent │  │ Search Agent │
        │              │  │              │  │              │
        │ General AI   │  │ Python Expert│  │ Tavily Search│
        └──────┬───────┘  └──────┬───────┘  └──────┬───────┘
               │                 │                 │
               └─────────────────┼─────────────────┘
                                 │
                                 ▼
                         ┌─────────────────┐
                         │    Response     │
                         └─────────────────┘
