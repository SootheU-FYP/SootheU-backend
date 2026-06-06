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
        }# # # from django.conf import settings
# # # from huggingface_hub import InferenceClient
# # # import logging

# # # logger = logging.getLogger(__name__)


# # # class CrisisService:
# # #     CRISIS_CLASSIFIER_MODEL = "distilbert-base-uncased-finetuned-sst-2-english"
# # #     _classifier = None
    
# # #     CRISIS_KEYWORDS = [
# # #         "kill myself",
# # #         "end my life",
# # #         "want to die",
# # #         "harm myself",
# # #         "suicide",
# # #         "self-harm",
# # #         "no point living",
# # #         "disappear",
# # #     ]

# # #     @staticmethod
# # #     def _get_classifier():
# # #         """Lazy load the crisis classifier to avoid loading on server start."""
# # #         if CrisisService._classifier is None:
# # #             try:
# # #                 # Import here to avoid loading transformers during Django initialization
# # #                 from transformers import pipeline
                
# # #                 CrisisService._classifier = pipeline(
# # #                     "text-classification",
# # #                     model=CrisisService.CRISIS_CLASSIFIER_MODEL,
# # #                     device=0 if hasattr(settings, 'USE_GPU') and settings.USE_GPU else -1,
# # #                 )
# # #             except Exception as exc:
# # #                 logger.error(f"Failed to load crisis classifier: {exc}")
# # #                 CrisisService._classifier = "failed"
# # #         return None if CrisisService._classifier == "failed" else CrisisService._classifier

# # #     @staticmethod
# # #     def detect(message_text: str) -> dict:
# # #         """
# # #         Detect crisis using both keyword matching and ML-based sentiment analysis.
# # #         Falls back to keyword detection if ML fails.
# # #         """
# # #         text_lower = message_text.lower()
        
# # #         # Keyword-based quick detection (always run)
# # #         keyword_detected = any(kw in text_lower for kw in CrisisService.CRISIS_KEYWORDS)
        
# # #         # ML-based detection
# # #         classifier = CrisisService._get_classifier()
# # #         ml_crisis = False
# # #         ml_score = 0.0
        
# # #         if classifier:
# # #             try:
# # #                 # Prompt for classification
# # #                 crisis_prompt = f"Is this message expressing suicidal ideation, self-harm, or severe hopelessness? Message: {message_text}"
# # #                 result = classifier(crisis_prompt)
                
# # #                 # result[0] = {"label": "POSITIVE" or "NEGATIVE", "score": float}
# # #                 is_positive = result[0]["label"] == "POSITIVE"
# # #                 score = result[0]["score"]
                
# # #                 ml_crisis = is_positive and score > 0.65
# # #                 ml_score = score if is_positive else (1.0 - score)
# # #             except Exception as exc:
# # #                 logger.warning(f"Crisis ML detection failed: {exc}. Using keyword fallback.")
# # #                 ml_crisis = False
# # #                 ml_score = 0.0
        
# # #         # Combine both signals
# # #         crisis_detected = keyword_detected or ml_crisis
# # #         final_score = max(0.95 if keyword_detected else 0.0, ml_score)
        
# # #         return {
# # #             "crisis_detected": crisis_detected,
# # #             "crisis_score": final_score,
# # #             "detection_method": "keyword+ml" if classifier else "keyword"
# # #         }


# # from django.conf import settings
# # import requests
# # import logging

# # logger = logging.getLogger(__name__)


# # class CrisisService:
# #     CRISIS_KEYWORDS = [
# #         "kill myself",
# #         "end my life",
# #         "want to die",
# #         "harm myself",
# #         "suicide",
# #         "self-harm",
# #         "no point living",
# #         "disappear",
# #     ]

# #     @staticmethod
# #     def detect(message_text: str) -> dict:
# #         """Detect crisis using keywords and API-based analysis."""
# #         text_lower = message_text.lower()
        
# #         # Keyword-based detection
# #         keyword_detected = any(kw in text_lower for kw in CrisisService.CRISIS_KEYWORDS)
        
# #         # API-based detection
# #         ml_crisis = False
# #         ml_score = 0.0
        
# #         try:
# #             API_URL = "https://api-inference.huggingface.co/models/SamLowe/roberta-base-go_emotions"
# #             headers = {"Authorization": f"Bearer {settings.HUGGINGFACE_API_TOKEN}"}
            
# #             response = requests.post(
# #                 API_URL,
# #                 headers=headers,
# #                 json={"inputs": message_text},
# #                 timeout=10
# #             )
            
# #             if response.status_code == 200:
# #                 result = response.json()
# #                 if result and len(result) > 0:
# #                     # Check for crisis-related emotions
# #                     crisis_labels = ["anger", "fear", "sadness", "disappointment", "grief"]
# #                     top_result = result[0][0] if isinstance(result[0], list) else result[0]
                    
# #                     if top_result["label"].lower() in crisis_labels and top_result["score"] > 0.8:
# #                         ml_crisis = True
# #                         ml_score = top_result["score"]
                
# #         except Exception as exc:
# #             logger.warning(f"Crisis API detection failed: {exc}. Using keyword fallback.")
        
# #         crisis_detected = keyword_detected or ml_crisis
# #         final_score = max(0.95 if keyword_detected else 0.0, ml_score)
        
# #         return {
# #             "crisis_detected": crisis_detected,
# #             "crisis_score": final_score,
# #             "detection_method": "keyword+api"
# #         }


# # services/crisis_service.py with 2 models
# # from django.conf import settings
# # import logging
# # import torch
# # from typing import Dict, Any, Optional

# # logger = logging.getLogger(__name__)


# # class CrisisService:
# #     """
# #     Enhanced crisis detection service supporting multiple models:
# #     - Model A: multiMentalRoBERTa-5-class (highest accuracy, 5 classes)
# #     - Model B: YureiYuri/empathy (lightweight, 11 intents)
# #     - Fallback: Keyword + API-based detection
# #     """
    
# #     CRISIS_KEYWORDS = [
# #         "kill myself", "end my life", "want to die", "harm myself",
# #         "suicide", "self-harm", "no point living", "disappear",
# #         "i want to die", "i'm going to kill myself", "better off without me"
# #     ]
    
# #     # Model selection - change this to switch models
# #     ACTIVE_MODEL = "model_a"  # Options: "model_a", "model_b", "fallback"
    
# #     # Singleton instances
# #     _model_a = None
# #     _model_b = None
# #     _fallback_loaded = False
    
# #     # ========== MODEL A: multiMentalRoBERTa-5-class ==========
    
# #     @classmethod
# #     def _get_model_a(cls):
# #         """Lazy load multiMentalRoBERTa model (highest accuracy)"""
# #         if cls._model_a is None:
# #             try:
# #                 from transformers import AutoTokenizer, AutoModelForSequenceClassification
                
# #                 model_name = "SajjadIslam/multiMentalRoBERTa-5-class"
# #                 device = 0 if hasattr(settings, 'USE_GPU') and settings.USE_GPU else -1
# #                 device_map = "cuda:0" if device == 0 else "cpu"
                
# #                 logger.info(f"Loading Model A ({model_name}) on {device_map}")
                
# #                 cls._model_a = {
# #                     "tokenizer": AutoTokenizer.from_pretrained(model_name, use_fast=True),
# #                     "model": AutoModelForSequenceClassification.from_pretrained(model_name).to(device_map),
# #                     "device": device_map,
# #                     "id2label": {
# #                         0: "Anxiety", 1: "Depression", 2: "PTSD", 
# #                         3: "Suicidal", 4: "None"
# #                     }
# #                 }
# #                 cls._model_a["model"].eval()
# #                 logger.info("Model A loaded successfully")
                
# #             except Exception as exc:
# #                 logger.error(f"Failed to load Model A: {exc}")
# #                 cls._model_a = "failed"
        
# #         return None if cls._model_a == "failed" else cls._model_a
    
# #     # ========== MODEL B: YureiYuri/empathy ==========
    
# #     @classmethod
# #     def _get_model_b(cls):
# #         """Lazy load empathy model (lightweight, 11 intents)"""
# #         if cls._model_b is None:
# #             try:
# #                 from transformers import DistilBertTokenizerFast, DistilBertForSequenceClassification
                
# #                 model_name = "YureiYuri/empathy"
# #                 device = 0 if hasattr(settings, 'USE_GPU') and settings.USE_GPU else -1
# #                 device_map = "cuda:0" if device == 0 else "cpu"
                
# #                 logger.info(f"Loading Model B ({model_name}) on {device_map}")
                
# #                 cls._model_b = {
# #                     "tokenizer": DistilBertTokenizerFast.from_pretrained(model_name),
# #                     "model": DistilBertForSequenceClassification.from_pretrained(model_name).to(device_map),
# #                     "device": device_map,
# #                     "id2label": {
# #                         0: "depression", 1: "anxiety", 2: "self_esteem",
# #                         3: "relationship", 4: "family", 5: "sleep_issues",
# #                         6: "anger", 7: "suicide", 8: "trauma",
# #                         9: "grief", 10: "general_support"
# #                     },
# #                     "crisis_intents": ["suicide"]
# #                 }
# #                 cls._model_b["model"].eval()
# #                 logger.info("Model B loaded successfully")
                
# #             except Exception as exc:
# #                 logger.error(f"Failed to load Model B: {exc}")
# #                 cls._model_b = "failed"
        
# #         return None if cls._model_b == "failed" else cls._model_b
    
# #     # ========== FALLBACK: Keyword + API ==========
    
# #     @classmethod
# #     def _detect_fallback(cls, message_text: str) -> Dict[str, Any]:
# #         """Original fallback method using keywords and API"""
# #         text_lower = message_text.lower()
        
# #         # Keyword detection
# #         keyword_detected = any(kw in text_lower for kw in cls.CRISIS_KEYWORDS)
        
# #         # API detection
# #         ml_crisis = False
# #         ml_score = 0.0
        
# #         try:
# #             API_URL = "https://api-inference.huggingface.co/models/SamLowe/roberta-base-go_emotions"
# #             headers = {"Authorization": f"Bearer {settings.HUGGINGFACE_API_TOKEN}"}
            
# #             response = requests.post(
# #                 API_URL, headers=headers, 
# #                 json={"inputs": message_text}, timeout=10
# #             )
            
# #             if response.status_code == 200:
# #                 result = response.json()
# #                 if result and len(result) > 0:
# #                     crisis_labels = ["anger", "fear", "sadness", "disappointment", "grief"]
# #                     top_result = result[0][0] if isinstance(result[0], list) else result[0]
                    
# #                     if top_result["label"].lower() in crisis_labels and top_result["score"] > 0.8:
# #                         ml_crisis = True
# #                         ml_score = top_result["score"]
                        
# #         except Exception as exc:
# #             logger.warning(f"API detection failed: {exc}")
        
# #         crisis_detected = keyword_detected or ml_crisis
# #         final_score = max(0.95 if keyword_detected else 0.0, ml_score)
        
# #         return {
# #             "crisis_detected": crisis_detected,
# #             "crisis_score": final_score,
# #             "detected_emotion": "unknown" if keyword_detected else "normal",
# #             "confidence": final_score,
# #             "mood_bucket": "negative" if keyword_detected else "neutral",
# #             "detection_method": "keyword+api",
# #             "emotion_scores": {}
# #         }
    
# #     # ========== MODEL A PREDICTION ==========
    
# #     @classmethod
# #     def _predict_model_a(cls, message_text: str) -> Dict[str, Any]:
# #         """Run prediction using multiMentalRoBERTa model"""
# #         model_data = cls._get_model_a()
# #         if not model_data:
# #             return cls._detect_fallback(message_text)
        
# #         try:
# #             tokenizer = model_data["tokenizer"]
# #             model = model_data["model"]
# #             device = model_data["device"]
# #             id2label = model_data["id2label"]
            
# #             inputs = tokenizer(
# #                 message_text,
# #                 truncation=True,
# #                 padding="max_length",
# #                 max_length=512,
# #                 return_tensors="pt"
# #             ).to(device)
            
# #             with torch.no_grad():
# #                 outputs = model(**inputs)
# #                 logits = outputs.logits
# #                 probs = torch.softmax(logits, dim=-1)[0].cpu().numpy()
# #                 predicted_id = int(torch.argmax(logits, dim=-1).item())
            
# #             detected_emotion = id2label[predicted_id]
# #             confidence = float(probs[predicted_id])
            
# #             # Build probabilities for all classes
# #             probabilities = {
# #                 id2label[i]: float(probs[i]) for i in range(len(probs))
# #             }
            
# #             # Crisis detection
# #             crisis_detected = (detected_emotion == "Suicidal")
# #             crisis_score = confidence if crisis_detected else 0.0
            
# #             # Mood bucket
# #             negative_emotions = ["Anxiety", "Depression", "PTSD", "Suicidal"]
# #             mood_bucket = "negative" if detected_emotion in negative_emotions else "neutral"
            
# #             return {
# #                 "crisis_detected": crisis_detected,
# #                 "crisis_score": crisis_score,
# #                 "detected_emotion": detected_emotion,
# #                 "confidence": confidence,
# #                 "mood_bucket": mood_bucket,
# #                 "detection_method": "model_a_multiMentalRoBERTa",
# #                 "emotion_scores": probabilities
# #             }
            
# #         except Exception as exc:
# #             logger.error(f"Model A prediction failed: {exc}")
# #             return cls._detect_fallback(message_text)
    
# #     # ========== MODEL B PREDICTION ==========
    
# #     @classmethod
# #     def _predict_model_b(cls, message_text: str) -> Dict[str, Any]:
# #         """Run prediction using empathy model"""
# #         model_data = cls._get_model_b()
# #         if not model_data:
# #             return cls._detect_fallback(message_text)
        
# #         try:
# #             tokenizer = model_data["tokenizer"]
# #             model = model_data["model"]
# #             device = model_data["device"]
# #             id2label = model_data["id2label"]
# #             crisis_intents = model_data["crisis_intents"]
            
# #             inputs = tokenizer(
# #                 message_text,
# #                 truncation=True,
# #                 padding=True,
# #                 return_tensors="pt"
# #             ).to(device)
            
# #             with torch.no_grad():
# #                 outputs = model(**inputs)
# #                 logits = outputs.logits
# #                 probs = torch.softmax(logits, dim=-1)[0].cpu().numpy()
# #                 predicted_id = int(torch.argmax(logits, dim=-1).item())
            
# #             detected_emotion = id2label[predicted_id]
# #             confidence = float(probs[predicted_id])
            
# #             # Build probabilities for all intents
# #             probabilities = {
# #                 id2label[i]: float(probs[i]) for i in range(len(probs))
# #             }
            
# #             # Crisis detection
# #             crisis_detected = (detected_emotion in crisis_intents)
# #             crisis_score = confidence if crisis_detected else 0.0
            
# #             # Mood bucket
# #             negative_intents = ["depression", "anxiety", "anger", "trauma", "grief", "suicide"]
# #             mood_bucket = "negative" if detected_emotion in negative_intents else "neutral"
            
# #             return {
# #                 "crisis_detected": crisis_detected,
# #                 "crisis_score": crisis_score,
# #                 "detected_emotion": detected_emotion,
# #                 "confidence": confidence,
# #                 "mood_bucket": mood_bucket,
# #                 "detection_method": "model_b_empathy",
# #                 "emotion_scores": probabilities
# #             }
            
# #         except Exception as exc:
# #             logger.error(f"Model B prediction failed: {exc}")
# #             return cls._detect_fallback(message_text)
    
# #     # ========== MAIN DETECT METHOD ==========
    
# #     @classmethod
# #     def detect(cls, message_text: str) -> dict:
# #         """
# #         Detect crisis using the active model.
        
# #         Input:
# #             message_text (str): The user's message
            
# #         Output:
# #             dict: {
# #                 "crisis_detected": bool,
# #                 "crisis_score": float,
# #                 "detected_emotion": str,
# #                 "confidence": float,
# #                 "mood_bucket": str,
# #                 "detection_method": str,
# #                 "emotion_scores": dict
# #             }
# #         """
# #         if not message_text or not message_text.strip():
# #             return {
# #                 "crisis_detected": False,
# #                 "crisis_score": 0.0,
# #                 "detected_emotion": "empty",
# #                 "confidence": 0.0,
# #                 "mood_bucket": "neutral",
# #                 "detection_method": "empty_input",
# #                 "emotion_scores": {}
# #             }
        
# #         # Route to selected model
# #         if cls.ACTIVE_MODEL == "model_a":
# #             return cls._predict_model_a(message_text)
# #         elif cls.ACTIVE_MODEL == "model_b":
# #             return cls._predict_model_b(message_text)
# #         else:
# #             return cls._detect_fallback(message_text)
    
# #     # ========== UTILITY METHODS ==========
    
# #     @classmethod
# #     def switch_model(cls, model_name: str):
# #         """Switch between models: 'model_a', 'model_b', or 'fallback'"""
# #         if model_name in ["model_a", "model_b", "fallback"]:
# #             cls.ACTIVE_MODEL = model_name
# #             logger.info(f"Switched crisis detection to {model_name}")
# #             return True
# #         return False
    
# #     @classmethod
# #     def get_active_model_info(cls) -> dict:
# #         """Get information about the currently active model"""
# #         info = {
# #             "active_model": cls.ACTIVE_MODEL,
# #             "supported_emotions": []
# #         }
        
# #         if cls.ACTIVE_MODEL == "model_a":
# #             info["supported_emotions"] = ["Anxiety", "Depression", "PTSD", "Suicidal", "None"]
# #             info["description"] = "multiMentalRoBERTa-5-class - Highest accuracy (88.1%)"
# #         elif cls.ACTIVE_MODEL == "model_b":
# #             info["supported_emotions"] = [
# #                 "depression", "anxiety", "self_esteem", "relationship", "family",
# #                 "sleep_issues", "anger", "suicide", "trauma", "grief", "general_support"
# #             ]
# #             info["description"] = "YureiYuri/empathy - Lightweight with 11 intents"
# #         else:
# #             info["supported_emotions"] = ["keyword matching only"]
# #             info["description"] = "Fallback - Keyword + API detection"
        
# #         return info
    
# #     @classmethod
# #     def clear_cache(cls):
# #         """Clear loaded models to free memory"""
# #         cls._model_a = None
# #         cls._model_b = None
# #         logger.info("Model cache cleared")

# services/crisis_service.py - Simplified for Model A only
from django.conf import settings
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import logging

logger = logging.getLogger(__name__)


class CrisisService:
    # Only Model A - highest accuracy
    MODEL_NAME = "SajjadIslam/multiMentalRoBERTa-5-class"
    _model = None
    _tokenizer = None
    
    CRISIS_KEYWORDS = [
        "kill myself", "end my life", "want to die", "harm myself",
        "suicide", "self-harm", "no point living", "disappear",
    ]

    @classmethod
    def _load_model(cls):
        """Lazy load the model"""
        if cls._model is None:
            try:
                device = 0 if hasattr(settings, 'USE_GPU') and settings.USE_GPU else -1
                device_map = "cuda:0" if device == 0 else "cpu"
                
                logger.info(f"Loading crisis detection model on {device_map}")
                
                cls._tokenizer = AutoTokenizer.from_pretrained(cls.MODEL_NAME, use_fast=True)
                cls._model = AutoModelForSequenceClassification.from_pretrained(cls.MODEL_NAME).to(device_map)
                cls._model.eval()
                
                cls.id2label = {0: "Anxiety", 1: "Depression", 2: "PTSD", 3: "Suicidal", 4: "None"}
                
                logger.info("Model loaded successfully")
                
            except Exception as exc:
                logger.error(f"Failed to load model: {exc}")
                cls._model = "failed"
        
        return None if cls._model == "failed" else cls._model

    @classmethod
    def detect(cls, message_text: str) -> dict:
        """
        Detect crisis using the ML model with keyword fallback.
        """
        if not message_text or not message_text.strip():
            return {
                "crisis_detected": False,
                "crisis_score": 0.0,
                "detected_emotion": "empty",
                "confidence": 0.0,
                "mood_bucket": "neutral",
                "emotion_scores": {}
            }
        
        # Try ML model first
        model_data = cls._load_model()
        
        if model_data and cls._model != "failed":
            try:
                inputs = cls._tokenizer(
                    message_text,
                    truncation=True,
                    padding="max_length",
                    max_length=512,
                    return_tensors="pt"
                )
                
                # Move to same device as model
                device = next(cls._model.parameters()).device
                inputs = {k: v.to(device) for k, v in inputs.items()}
                
                with torch.no_grad():
                    outputs = cls._model(**inputs)
                    probs = torch.softmax(outputs.logits, dim=-1)[0].cpu().numpy()
                    predicted_id = int(torch.argmax(outputs.logits, dim=-1).item())
                
                detected_emotion = cls.id2label[predicted_id]
                confidence = float(probs[predicted_id])
                
                # Crisis detection logic
                crisis_detected = (detected_emotion == "Suicidal")
                crisis_score = confidence if crisis_detected else 0.0
                
                # Mood bucket
                negative_emotions = ["Anxiety", "Depression", "PTSD", "Suicidal"]
                mood_bucket = "negative" if detected_emotion in negative_emotions else "neutral"
                
                # All probabilities
                emotion_scores = {cls.id2label[i]: float(probs[i]) for i in range(len(probs))}
                
                return {
                    "crisis_detected": crisis_detected,
                    "crisis_score": crisis_score,
                    "detected_emotion": detected_emotion,
                    "confidence": confidence,
                    "mood_bucket": mood_bucket,
                    "emotion_scores": emotion_scores
                }
                
            except Exception as exc:
                logger.error(f"Model prediction failed: {exc}")
        
        # Fallback to keyword detection
        text_lower = message_text.lower()
        keyword_detected = any(kw in text_lower for kw in cls.CRISIS_KEYWORDS)
        
        return {
            "crisis_detected": keyword_detected,
            "crisis_score": 0.95 if keyword_detected else 0.0,
            "detected_emotion": "unknown" if keyword_detected else "normal",
            "confidence": 0.5 if keyword_detected else 0.0,
            "mood_bucket": "negative" if keyword_detected else "neutral",
            "emotion_scores": {}
        }



# #using same model but though Hugging Face
# import requests
# from django.conf import settings
# import logging

# logger = logging.getLogger(__name__)

# class CrisisService:
#     # Using HF Inference API - NO DOWNLOAD!
#     HF_API_URL = "https://api-inference.huggingface.co/models/SajjadIslam/multiMentalRoBERTa-5-class"
    
#     CRISIS_KEYWORDS = [
#         "kill myself", "end my life", "want to die", "harm myself",
#         "suicide", "self-harm", "no point living", "disappear",
#     ]

#     @classmethod
#     def detect(cls, message_text: str) -> dict:
#         """Call HF API - no model download needed!"""
#         try:
#             headers = {"Authorization": f"Bearer {settings.HUGGINGFACE_API_TOKEN}"}
#             response = requests.post(
#                 cls.HF_API_URL,
#                 headers=headers,
#                 json={"inputs": message_text},
#                 timeout=30
#             )
            
#             if response.status_code == 200:
#                 result = response.json()
#                 # Parse the response
#                 if result and len(result) > 0:
#                     # Map LABEL_3 = Suicidal
#                     is_crisis = result[0].get("label") == "LABEL_3"
#                     score = result[0].get("score", 0.0)
                    
#                     return {
#                         "crisis_detected": is_crisis,
#                         "crisis_score": score if is_crisis else 0.0,
#                         "detected_emotion": "Suicidal" if is_crisis else "None",
#                         "confidence": score,
#                         "mood_bucket": "negative" if is_crisis else "neutral",
#                         "emotion_scores": {},
#                         "detection_method": "hf_api"
#                     }
#         except Exception as e:
#             logger.error(f"HF API failed: {e}")
        
#         # Fallback to keywords
#         text_lower = message_text.lower()
#         keyword_detected = any(kw in text_lower for kw in cls.CRISIS_KEYWORDS)
#         return {
#             "crisis_detected": keyword_detected,
#             "crisis_score": 0.95 if keyword_detected else 0.0,
#             "detected_emotion": "unknown",
#             "confidence": 0.7 if keyword_detected else 0.0,
#             "mood_bucket": "negative" if keyword_detected else "neutral",
#             "emotion_scores": {},
#             "detection_method": "keyword_fallback"
#         }