from google.oauth2 import service_account # Allow authenticate with Google APIs without user login with account service json file key
from googleapiclient.discovery import build #imports Google's API client builder to create a client object to interact with Google services
from django.conf import settings


class GoogleMeetService:

    @staticmethod
    def create_meeting(appointment):

        # Load google authentication credentials from a JSON file.
        credentials = service_account.Credentials.from_service_account_file(
            settings.GOOGLE_SERVICE_ACCOUNT_FILE,   #path to json credential file
            scopes=["https://www.googleapis.com/auth/calendar"]  # Tell Google that we need calender API permission
        )

        # Create Google Calendar API client
        service = build("calendar", "v3", credentials=credentials)

        start_time = appointment.scheduled_start
        end_time = appointment.scheduled_end

        event = {
            "summary": "Therapy Session",
            "start": {
                "dateTime": start_time.isoformat(),
                "timeZone": "UTC",
            },
            "end": {
                "dateTime": end_time.isoformat(),
                "timeZone": "UTC",
            },
            # This tells Google to create a video meeting
            "conferenceData": {
                "createRequest": {
                    "requestId": f"session-{appointment.id}", #unique identifier to prevent duplicate meeting creation
                    "conferenceSolutionKey": {"type": "hangoutsMeet"}, # tells google that meeting type is google meet
                }
            },
        }

        created_event = (
            service.events()
            .insert(
                calendarId="primary",
                body=event,
                conferenceDataVersion=1
            )
            .execute()
        )

        return {
            "meeting_link": created_event.get("hangoutLink"),
            "event_id": created_event.get("id"),
        }