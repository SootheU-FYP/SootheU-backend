import re


class CrisisService:
    CRISIS_PATTERNS = [
        r"\bwant to die\b",
        r"\bkill myself\b",
        r"\bend my life\b",
        r"\bself harm\b",
        r"\bdisappear forever\b",
    ]

    @staticmethod
    def detect(message_text: str) -> dict:
        text = message_text.lower()

        detected = any(re.search(pattern, text) for pattern in CrisisService.CRISIS_PATTERNS)

        return {
            "crisis_detected": detected,
            "crisis_score": 0.95 if detected else 0.0
        }