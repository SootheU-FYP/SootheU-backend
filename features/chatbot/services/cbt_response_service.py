class CBTResponseService:
    # This is a very basic implementation of a CBT-based response generator. - model will be added in future iterations.
    @staticmethod
    def generate(*, message_text: str, detected_emotion: str, mood_bucket: str, crisis_detected: bool) -> str:
        if crisis_detected:
            return (
                "I’m really glad you told me this. "
                "Your safety matters. Please reach out to a trusted person or local emergency support right now."
            )

        if detected_emotion == "sadness":
            return (
                "That sounds really heavy, and I’m sorry you’re carrying it. "
                "What feels like the hardest part right now?"
            )

        if detected_emotion == "fear":
            return (
                "That sounds stressful. "
                "Can you tell me what feels most worrying about this right now?"
            )

        if detected_emotion == "anger":
            return (
                "It sounds like something really frustrated you. "
                "What happened that pushed things there?"
            )

        return (
            "Thank you for sharing that with me. "
            "Can you tell me a little more about what’s been going on?"
        )