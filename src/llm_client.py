"""
Grpq API wrapper, Handles sending messges to the LLM along with tools schemas, ans retruns the raw response for main.py to process
"""

import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def get_llm_response(messages: list, tools: list):
    """
    Sends the conversation history to Groq along with available tools, and returns the model's response.
    """

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        tools=tools,
        tool_choice="auto",
        temperature=0.2,
    )

    return response.choices[0].message