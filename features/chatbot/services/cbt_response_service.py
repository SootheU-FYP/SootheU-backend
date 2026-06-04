import logging

logger = logging.getLogger(__name__)

class CBTResponseService:
    """
    CBT-based response generator using Llama 2/3 for high-quality conversational responses.
    Falls back to template-based responses if model fails.
    """
    
    # Using a smaller Llama model suitable for inference
    LLAMA_MODEL_ID = "meta-llama/Llama-2-7b-chat-hf"  # or use quantized version
    _model = None
    _tokenizer = None
    
    # Hardcoded Hugging Face token
    HUGGINGFACE_API_TOKEN = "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"
    
    CRISIS_RESPONSE = (
        "I'm really concerned about your safety right now. "
        "Please reach out to emergency services or a crisis helpline immediately. "
        "You matter, and help is available."
    )
    
    CBT_SYSTEM_PROMPT = """You are SootheU, a warm, empathetic mental health support chatbot trained in Cognitive Behavioral Therapy (CBT) principles.

Your role:
- Validate the user's emotions and experiences
- Ask gentle, non-judgmental follow-up questions
- Suggest simple coping techniques (breathing, grounding, thought records)
- Use CBT techniques like cognitive reframing and behavioral activation
- Be supportive but not prescriptive
- Never diagnose, medicate, or replace human therapy
- Keep responses brief (1-2 sentences max)
- Always maintain boundaries and safety

If the user expresses crisis thoughts, prioritize safety first."""

    @staticmethod
    def _get_model_and_tokenizer():
        """Lazy load the Llama model and tokenizer."""
        if CBTResponseService._model is None or CBTResponseService._tokenizer is None:
            try:
                # Import here to avoid loading torch/transformers during Django initialization
                from transformers import AutoTokenizer, AutoModelForCausalLM
                import torch
                
                device = "cuda" if torch.cuda.is_available() else "cpu"
                
                CBTResponseService._tokenizer = AutoTokenizer.from_pretrained(
                    CBTResponseService.LLAMA_MODEL_ID,
                    trust_remote_code=True,
                    token=CBTResponseService.HUGGINGFACE_API_TOKEN,
                )
                
                CBTResponseService._model = AutoModelForCausalLM.from_pretrained(
                    CBTResponseService.LLAMA_MODEL_ID,
                    trust_remote_code=True,
                    token=CBTResponseService.HUGGINGFACE_API_TOKEN,
                    dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                    device_map="auto" if torch.cuda.is_available() else device,
                )
                
                logger.info(f"Loaded Llama model on device: {device}")
            except Exception as exc:
                logger.error(f"Failed to load Llama model: {exc}")
                CBTResponseService._model = "failed"
                CBTResponseService._tokenizer = "failed"
        
        if CBTResponseService._model == "failed":
            return None, None
        return CBTResponseService._model, CBTResponseService._tokenizer

    @staticmethod
    def generate(
        *,
        message_text: str,
        detected_emotion: str,
        mood_bucket: str,
        crisis_detected: bool,
        conversation_history: list = None
    ) -> str:
        """
        Generate a CBT-based response using Llama with conversation history context.
        
        Args:
            message_text: Current user message
            detected_emotion: Detected emotion from analysis
            mood_bucket: Mood intensity bucket
            crisis_detected: Whether crisis was detected
            conversation_history: List of previous messages (optional) for context
        
        Returns:
            Generated response string or fallback template
        """
        # Always prioritize crisis safety
        if crisis_detected:
            return CBTResponseService.CRISIS_RESPONSE
        
        model, tokenizer = CBTResponseService._get_model_and_tokenizer()
        
        # If model failed to load, use fallback
        if model is None or tokenizer is None:
            return CBTResponseService._fallback_response(detected_emotion)
        
        try:
            # Build context from conversation history
            context = CBTResponseService._build_context(conversation_history, detected_emotion)
            
            # Construct the prompt
            prompt = f"""{CBTResponseService.CBT_SYSTEM_PROMPT}

Conversation Context:
{context}

User's Current Emotion: {detected_emotion} (Intensity: {mood_bucket})

User: {message_text}

Assistant (keep response to 1-2 sentences max):"""
            
            # Tokenize
            inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=2048)
            input_ids = inputs["input_ids"].to(model.device)
            
            # Import torch here for inference
            import torch
            
            # Generate
            with torch.no_grad():
                output_ids = model.generate(
                    input_ids,
                    max_new_tokens=100,
                    temperature=0.7,
                    top_p=0.9,
                    do_sample=True,
                    pad_token_id=tokenizer.eos_token_id,
                )
            
            # Decode
            full_response = tokenizer.decode(output_ids[0], skip_special_tokens=True)
            
            # Extract just the assistant's response (after "Assistant:")
            if "Assistant:" in full_response:
                response = full_response.split("Assistant:")[-1].strip()
            else:
                response = full_response.strip()
            
            # Sanitize: remove any lingering prompt artifacts
            response = CBTResponseService._sanitize_response(response, message_text)
            
            # If response is too short or suspicious, use fallback
            if len(response.split()) < 5 or "user:" in response.lower() or "assistant:" in response.lower():
                return CBTResponseService._fallback_response(detected_emotion)
            
            return response
            
        except Exception as exc:
            logger.error(f"Llama generation failed: {exc}")
            return CBTResponseService._fallback_response(detected_emotion)

    @staticmethod
    def _build_context(conversation_history: list, detected_emotion: str) -> str:
        """Build context from conversation history (last 5 messages)."""
        if not conversation_history:
            return f"This is the start of the conversation. User is experiencing {detected_emotion}."
        
        context_lines = []
        for msg in conversation_history[-5:]:
            sender = "User" if msg.get("sender") == "client" else "Assistant"
            content = msg.get("content", "")[:200]  # Limit to 200 chars per message
            context_lines.append(f"{sender}: {content}")
        
        return "\n".join(context_lines)

    @staticmethod
    def _sanitize_response(response: str, original_message: str) -> str:
        """Clean up response to remove artifacts and ensure quality."""
        # Remove if it's just echoing the user
        if response.lower().strip() == original_message.lower().strip():
            return ""
        
        # Remove incomplete sentences
        if not response.endswith(('.', '!', '?')):
            # Try to truncate to last sentence
            for punct in ['.', '!', '?']:
                if punct in response:
                    response = response[:response.rfind(punct) + 1]
                    break
        
        return response.strip()

    @staticmethod
    def _fallback_response(emotion: str) -> str:
        """Provide template-based fallback if Llama fails."""
        fallback_map = {
            "sadness": (
                "That sounds really heavy. "
                "Can you tell me what's been the hardest part?"
            ),
            "fear": (
                "It sounds like something is worrying you. "
                "What feels most overwhelming right now?"
            ),
            "anger": (
                "It sounds like something frustrated you. "
                "What happened?"
            ),
            "joy": (
                "I'm glad you're feeling good! "
                "What's been helping?"
            ),
            "neutral": (
                "Thank you for sharing. "
                "Can you tell me a bit more about what's on your mind?"
            ),
        }
        
        emotion_key = emotion.lower() if emotion else "neutral"
        return fallback_map.get(emotion_key, fallback_map["neutral"])
