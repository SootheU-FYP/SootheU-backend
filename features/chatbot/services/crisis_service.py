from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class CrisisService:
    CRISIS_CLASSIFIER_MODEL = "distilbert-base-uncased-finetuned-sst-2-english"
    _classifier = None
    
    CRISIS_KEYWORDS = [
        "kill myself",
        "end my life",
        "want to die",
        "harm myself",
        "suicide",
        "self-harm",
        "no point living",
        "disappear",
    ]

    @staticmethod
    def _get_classifier():
        """Lazy load the crisis classifier to avoid loading on server start."""
        if CrisisService._classifier is None:
            try:
                # Import here to avoid loading transformers during Django initialization
                from transformers import pipeline
                
                CrisisService._classifier = pipeline(
                    "text-classification",
                    model=CrisisService.CRISIS_CLASSIFIER_MODEL,
                    device=0 if hasattr(settings, 'USE_GPU') and settings.USE_GPU else -1,
                )
            except Exception as exc:
                logger.error(f"Failed to load crisis classifier: {exc}")
                CrisisService._classifier = "failed"
        return None if CrisisService._classifier == "failed" else CrisisService._classifier

    @staticmethod
    def detect(message_text: str) -> dict:
        """
        Detect crisis using both keyword matching and ML-based sentiment analysis.
        Falls back to keyword detection if ML fails.
        """
        text_lower = message_text.lower()
        
        # Keyword-based quick detection (always run)
        keyword_detected = any(kw in text_lower for kw in CrisisService.CRISIS_KEYWORDS)
        
        # ML-based detection
        classifier = CrisisService._get_classifier()
        ml_crisis = False
        ml_score = 0.0
        
        if classifier:
            try:
                # Prompt for classification
                crisis_prompt = f"Is this message expressing suicidal ideation, self-harm, or severe hopelessness? Message: {message_text}"
                result = classifier(crisis_prompt)
                
                # result[0] = {"label": "POSITIVE" or "NEGATIVE", "score": float}
                is_positive = result[0]["label"] == "POSITIVE"
                score = result[0]["score"]
                
                ml_crisis = is_positive and score > 0.65
                ml_score = score if is_positive else (1.0 - score)
            except Exception as exc:
                logger.warning(f"Crisis ML detection failed: {exc}. Using keyword fallback.")
                ml_crisis = False
                ml_score = 0.0
        
        # Combine both signals
        crisis_detected = keyword_detected or ml_crisis
        final_score = max(0.95 if keyword_detected else 0.0, ml_score)
        
        return {
            "crisis_detected": crisis_detected,
            "crisis_score": final_score,
            "detection_method": "keyword+ml" if classifier else "keyword"
        }