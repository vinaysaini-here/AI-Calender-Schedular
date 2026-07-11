"""
Tool functions for interacting with the Google Calendar API.
These functions are invoked by the LLM via tool calling.
"""



import datetime
import os
import json
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES =["https://www.googleapis.com/auth/calendar"]
CREDENTIALS_FILE ="credentials.json"
TOKEN_FILE = "token.json"
CONTACT_FILE ="contacts.json"


def get_calender_service():
    """Authenticate with the google Calender API and returns a resusable 'seervice' object by all other functions to perform calender operations"""
    creds =None

    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE,SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
            
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE,SCOPES)
            creds = flow.run_local_server(port=0)

            with open(TOKEN_FILE,"w")as token:
                token.write(creds.to_json())

    service =build("calendar","v3",credentials=creds)
    return service


def lookup_contact(name: str)-> dict: # type: ignore
    """Looks up an email address by name in contacts.json(case-insensitive)
    """

    try:
        if not os.path.exists(CONTACT_FILE):
            return {"status":"error", "message": "contacts.json file not found"}
        
        with open(CONTACT_FILE, "r") as f:
            contacts = json.load(f)
        
        key = name.strip().lower() 

        if key in contacts:
            return {"status":"success","name":name,"email":contacts[key]}
        else:
            return {
                "status": "not_found",
                "message": f"'{name}' not found in contacts. Ask the user for the email.",
            }
    except Exception as e:
        return {"status":"Error", "message":str(e)}



def check_availability(start_time:str , end_time:str) -> dict:
    """
    Checks wheather the given tie slot conflicts with any existing event.
    """

    try:
        service = get_calender_service()
        body = {
            "timeMin":start_time,
            "timeMax":end_time,
            "timeZone":"Asia/Kolkata",
            "items":[{"id":"primary"}],
        }

        result = service.freebusy().query(body=body).execute()
        busy_slots = result["calendars"]["primary"]["busy"]

        if not busy_slots:
            return {"status": "success", "available": True, "message": "This slot is free."}
        else:
            return {"status": "success", "available": False, "message": "This slot is Busy.","conflicts":busy_slots}
        
    except Exception as e:
        return {"status":"error", "messgae": str(e)}



def find_free_slots(time_min: str,time_max:str , duration_minutes: int=30) -> dict:
    """
    Finds free time slots within a given data range.
    """
    try:        
        service = get_calender_service()


        body = {
            "timeMin": time_min,
            "timeMax": time_max,
            "timeZone": "Asia/Kolkata",
            "items": [{"id": "primary"}],
        }

        result = service.freebusy().query(body=body).execute()
        busy_slots = result["calendars"]["primary"]["busy"]

        range_start = datetime.datetime.fromisoformat(time_min)
        range_end = datetime.datetime.fromisoformat(time_max)
        duration = datetime.timedelta(minutes=duration_minutes)

        busy_periods = []
        for slot in busy_slots:
            busy_periods.append((
                datetime.datetime.fromisoformat(slot["start"]),
                datetime.datetime.fromisoformat(slot["end"])
            ))

        busy_periods.sort(key=lambda x: x[0])

        free_slots =[]
        cursor = range_start

        for busy_start, busy_end in busy_periods:
            if busy_start - cursor>=duration:
                free_slots.append({
                    "start":cursor.isoformat(),
                    "end":busy_start.isoformat(),
                }) 
            cursor = max(cursor , busy_end)
        
        if range_end - cursor>=duration:
            free_slots.append({
                "start":cursor.isoformat(),
                "end":range_end.isoformat(),
            })

        if not free_slots:
            return {"status": "success", "message": "No free slots found in this range.", "free_slots": []}
        
        return {"status":"success", "free_slots":free_slots}
    except Exception as e:
        return {"status":"error", "message":str(e)}
    

def create_event(
        title:str,
        start_time:str,
        end_time:str,
        description:str="",
        attendees: list =None # type: ignore
) ->dict:
    """
    Creates a new event on Google Calendar, optionally sending invites to attendees.
    """
    try:
        service = get_calender_service()

        event = {
            "summary": title,
            "description": description,
            "start": {"dateTime": start_time, "timeZone": "Asia/Kolkata"},
            "end": {"dateTime": end_time, "timeZone": "Asia/Kolkata"},
        }

        if attendees:
            event["attendees"]=[{"email":email} for email in attendees]

        created_event = (
            service.events()
            .insert(calendarId="primary", body=event, sendUpdates ="all")
            .execute()
        )

        return {
            "status":"success",
            "message":f"EVent '{title}' created"+(" and invites sent." if attendees else "."),
            "event_link":created_event.get("htmlLink"),
            "event_id":created_event.get("id"),
        }
    
    except Exception as e:
        return {"status": "error", "message": str(e)}
        

def list_events(max_results: int=10, time_min: str = None)  -> dict: # type: ignore
    """
    Lists upcoming events from the calender.
    """

    try:
        service = get_calender_service()

        if time_min is None:
            time_min = datetime.datetime.utcnow().isoformat()+"Z"
        
        events_result = (
            service.events()
            .list(
                calendarId = "primary",
                timeMIN =time_min,
                maxResults = max_results,
                singleEvents= True,
                orderBy = "startTime"
            )
            .execute()
        )

        events = events_result.get("items", [])

        if not events:
            return {"status": "success", "message": "No upcoming events found.", "events": []}
        
        formatted_events =[]
        for event in events:
            start = event["start"].get("datetime", event["start"].get("date"))
            formatted_events.append({
                "id":event["id"],
                "title":event.get("summary","No title"),
                "start":"start"
            })

        return {"status":"success", "events": formatted_events}
    except Exception as e:
        return {"status": "error", "message": str(e)}



def delete_event(event_id:str) ->dict:
    """
    Deletes an event from the calender
    """

    try:
        service = get_calender_service()
        service.events().delete(calendarId="primary", eventId=event_id,sendUpdates="all").execute()
        return{"status": "success", "message":"Event deleted"}
    except Exception as e:
        return {"status": "error", "message": str(e)}