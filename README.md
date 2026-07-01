# Groq LangGraph Chatbot

A multi-purpose chatbot app built with Streamlit, LangGraph, and Groq. It supports conversational chat with a thread-based history experience and can be deployed easily on Streamlit Cloud.

Live App: https://groq-langgraph-chat.streamlit.app/

## Features
- Chat interface built with Streamlit
- Threaded conversation history
- LangGraph-based workflow
- Groq LLM integration
- Easy deployment on Streamlit Cloud

## Project Structure
- `streamlit.py` - Main Streamlit app entry point
- `chatbot_graph.py` - LangGraph chatbot workflow
- `requirements.txt` - Python dependencies
- `.env` - Local environment variables (not committed to Git)

## Requirements
- Python 3.11
- Streamlit
- LangChain / LangGraph
- Groq API key

## Setup locally
1. Clone the repository
2. Create and activate a virtual environment
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```
3. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```
4. Create a `.env` file in the project root and add your Groq key
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```
5. Run the app locally
   ```bash
   streamlit run streamlit.py
   ```

## Deploy on Streamlit Cloud
1. Push the project to GitHub
2. Open Streamlit Cloud and create a new app
3. Select the repository and branch
4. Set the main file path to `streamlit.py`
5. Add the secret variable in Streamlit Cloud:
   - Name: `GROQ_API_KEY`
   - Value: your Groq API key

## Notes
- The app uses Python 3.11 for better compatibility with Streamlit and LangChain dependencies.
- If you deploy on Streamlit Cloud, make sure the `GROQ_API_KEY` secret is configured.
- For local development, keep your API key in `.env`.

## Demo
Open the deployed app here:
https://groq-langgraph-chat.streamlit.app/
