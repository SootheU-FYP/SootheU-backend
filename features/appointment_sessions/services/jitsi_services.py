import uuid

class JitsiService:

    @staticmethod
    def create_meeting(appointment):
       
        unique_token = uuid.uuid4()

        meeting_link = f"https://meet.jit.si/sootheu-{appointment.id}-{unique_token}"

        return meeting_link