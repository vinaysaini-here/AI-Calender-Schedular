"""
Tool schema definitions passed to the LLM so it knows what tools are available , and what parameters each tool expects, Format follows the OpenAI -compatible tool-calling spec user by Groq
"""


TOOLS = [
    {
        "type":"function",
        "function": {
            "name":"lookup_contact",
            "description":"Look up a contact's email address by name.",
            "parameters": {
                "type":"object",
                "properties":{
                    "name":{
                        "type":"string",
                        "description":"The contact's name, e.g. 'Rahul'"
                    }
                },
                "required" :["name"]
            }

        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_availability",
            "description": "Check if a specific time slot is free or busy on the calendar.",
            "parameters": {
                "type": "object",
                "properties": {
                    "start_time": {
                        "type": "string",
                        "description": "ISO 8601 datetime, e.g. '2026-07-11T15:00:00+05:30'",
                    },
                    "end_time": {
                        "type": "string",
                        "description": "ISO 8601 datetime, e.g. '2026-07-11T16:00:00+05:30'",
                    },
                },
                "required": ["start_time", "end_time"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_availability",
            "description": "Check if a specific time slot is free or busy on the calendar.",
            "parameters": {
                "type": "object",
                "properties": {
                    "start_time": {
                        "type": "string",
                        "description": "ISO 8601 datetime, e.g. '2026-07-11T15:00:00+05:30'",
                    },
                    "end_time": {
                        "type": "string",
                        "description": "ISO 8601 datetime, e.g. '2026-07-11T16:00:00+05:30'",
                    },
                },
                "required": ["start_time", "end_time"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_event",
            "description": "Create a new calendar event, optionally inviting attendees by email.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "Title/summary of the event",
                    },
                    "start_time": {
                        "type": "string",
                        "description": "ISO 8601 datetime for event start",
                    },
                    "end_time": {
                        "type": "string",
                        "description": "ISO 8601 datetime for event end",
                    },
                    "description": {
                        "type": "string",
                        "description": "Optional event description",
                    },
                    "attendees": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Optional list of email addresses to invite",
                    },
                },
                "required": ["title", "start_time", "end_time"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_events",
            "description": "List upcoming events on the calendar.",
            "parameters": {
                "type": "object",
                "properties": {
                    "max_results": {
                        "type": "integer",
                        "description": "Number of events to return, default 10",
                    },
                    "time_min": {
                        "type": "string",
                        "description": "ISO 8601 datetime to list events from, default is now",
                    },
                },
                "required": [],
            },
        },
    },
    {
         "type": "function",
        "function": {
            "name": "delete_event",
            "description": "Delete a calendar event by its event ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "event_id": {
                        "type": "string",
                        "description": "The ID of the event to delete, obtained from list_events",
                    }
                },
                "required": ["event_id"],
            },
        },
    },
]