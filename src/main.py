"""
Main entry point. Runs the orchestration loop:
takes user input, talks to the LLM, executes tool calls, and prints the final response
"""

import json
import datetime

from src.llm_client import get_llm_response
from src.tool_schemas import TOOLS
from src.calendar_tools import (
    lookup_contact,
    check_availability,
    find_free_slots,
    create_event,
    list_events,
    delete_event,
)

AVAILABLE_TOOLS = {
    "lookup_contact": lookup_contact,
    "check_availability": check_availability,
    "find_free_slots": find_free_slots,
    "create_event": create_event,
    "list_events": list_events,
    "delete_event": delete_event,
}


MAX_ITERAIONS = 5

SYSTEM_PROMPT = f"""You are an AI calendar scheduling assistant.
Today's date and time is: {datetime.datetime.now().isoformat()}
You can look up contacts, check availability, find free time slots,
create events (with optional attendee invites), list events, and delete events.
Always resolve contact names to email addresses using lookup_contact before
inviting anyone. If a contact is not found, ask the user for the email.
When the user gives a vague date like "next week" or "tomorrow", compute the
actual ISO 8601 datetime yourself based on today's date before calling a tool.
Be concise and confirm actions clearly after they are completed."""


def run_agent(user_input:str, conversation_history: list)->str:
    """
    Runs one full turn of the agent loop for a single User message.
    """

    conversation_history.append({"role":"user","content":user_input})


    for _ in range(MAX_ITERAIONS):
        message= get_llm_response(conversation_history, TOOLS)

        if message.tool_calls:
            conversation_history.append({
                "role":"assistant",
                "content":message.content,
                "tool_calls":[
                    {
                        "id": tc.id,
                        "type": "function",
                        "function":{
                            "name": tc.function.name,
                            "arguments":tc.function.arguments,
                        },

                    }
                    for tc in message.tool_calls
                ],
            })

            for tool_call in message.tool_calls:
                func_name = tool_call.function.name
                func_args =json.loads(tool_call.function.arguments)

                if func_name in AVAILABLE_TOOLS:
                    result = AVAILABLE_TOOLS[func_name](**func_args)

                else:
                    result = {"status":"error", "message":f"Unknown tool: {func_name}"}
                
                conversation_history.append({
                    "role":"tool",
                    "tool_call_id":tool_call.id,
                    "content":json.dumps(result)
                })

            continue
        conversation_history.append({"role":"assistant", "content":message.content})
        return message.content # type: ignore
    
    return "Sorry, I couldn't complete the request within the allowed steps"

def main():
    print("AI Calendar Schedular. Type 'quit' to exit. \n")

    conversation_history = [{"role":"system","content":SYSTEM_PROMPT}]

    while True:
        user_input =input("You: ").strip()
        if user_input.lower() in ("quit", "exit"):
            break
        if not user_input:
            continue

        response = run_agent(user_input,conversation_history)
        print(f"Agent: {response}\n")


if __name__ == "__main__":
    main()
    
