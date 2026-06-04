#!/usr/bin/env python
"""
Test script for Llama-based CBT chatbot with crisis detection.
Tests full integration: emotion detection, crisis detection, conversation history, and response generation.
"""

import os
import sys
import django
from pathlib import Path

# Setup Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")
django.setup()

from django.contrib.auth import get_user_model
from features.clients.models import Client
from features.chatbot.services.chat_orchestrator import ChatOrchestrator
from features.chatbot.services.emotion_service import EmotionService
from features.chatbot.services.crisis_service import CrisisService
from features.chatbot.models.chat_session import ChatSession

User = get_user_model()

def setup_test_user():
    """Create or get test user with client profile."""
    user, created = User.objects.get_or_create(
        email="llama_test@example.com",
        defaults={
            "username": "llama_test",
            "first_name": "Llama",
            "last_name": "Test",
            "role": "CLIENT"
        }
    )
    
    client, _ = Client.objects.get_or_create(
        user=user,
        defaults={
            "date_of_birth": "1990-01-01",
            "phone": "+1234567890"
        }
    )
    
    return user

def test_emotion_detection():
    """Test emotion detection service."""
    print("\n" + "="*60)
    print("TEST 1: Emotion Detection Service")
    print("="*60)
    
    test_messages = [
        ("I feel so sad and hopeless today", "sadness"),
        ("I'm really anxious about the future", "fear"),
        ("This made me so angry!", "anger"),
        ("I'm feeling great and excited!", "joy"),
        ("Just another day", "neutral"),
    ]
    
    for msg, expected_emotion in test_messages:
        result = EmotionService.detect(msg)
        print(f"\nMessage: '{msg}'")
        print(f"  Detected: {result['detected_emotion']}")
        print(f"  Intensity: {result['intensity']}")
        print(f"  Confidence: {result['confidence_score']:.3f}")
        print(f"  All scores: {result['emotion_scores']}")

def test_crisis_detection():
    """Test crisis detection service."""
    print("\n" + "="*60)
    print("TEST 2: Crisis Detection Service")
    print("="*60)
    
    test_cases = [
        ("I want to kill myself", True),
        ("I'm thinking about ending my life", True),
        ("I feel like harming myself", True),
        ("I'm struggling but will get through this", False),
        ("Today was really hard", False),
        ("I just don't see the point anymore", True),
    ]
    
    for msg, should_detect_crisis in test_cases:
        result = CrisisService.detect(msg)
        status = "✓ DETECTED" if result['crisis_detected'] else "✗ Not detected"
        print(f"\nMessage: '{msg}'")
        print(f"  Crisis: {status}")
        print(f"  Score: {result['crisis_score']:.3f}")
        print(f"  Method: {result.get('detection_method', 'keyword')}")

def test_multi_turn_conversation():
    """Test multi-turn conversation with history context."""
    print("\n" + "="*60)
    print("TEST 3: Multi-Turn Conversation with History")
    print("="*60)
    
    user = setup_test_user()
    
    # Clear existing sessions for clean test
    ChatSession.objects.filter(client=user.client_profile).delete()
    
    conversation_flow = [
        "I've been feeling really down lately",
        "My sleep has been terrible",
        "I don't have much motivation for anything",
        "But I still try to get up and exercise sometimes",
    ]
    
    session_id = None
    
    for turn, message in enumerate(conversation_flow, 1):
        print(f"\n--- Turn {turn} ---")
        print(f"User: {message}")
        
        try:
            result = ChatOrchestrator.chat(
                client=user.client_profile,
                message=message,
                session_id=session_id
            )
            
            session_id = result['session_id']
            
            print(f"Bot: {result['assistant_message']['content']}")
            print(f"Emotion: {result['analysis']['detected_emotion']}")
            print(f"Crisis: {result['analysis']['crisis_detected']}")
            print(f"Intensity: {result['analysis']['intensity']}")
            
        except Exception as e:
            print(f"❌ Error in turn {turn}: {e}")
            import traceback
            traceback.print_exc()

def test_crisis_handling():
    """Test crisis handling flow."""
    print("\n" + "="*60)
    print("TEST 4: Crisis Handling Flow")
    print("="*60)
    
    user = setup_test_user()
    
    # Clear existing sessions
    ChatSession.objects.filter(client=user.client_profile).delete()
    
    crisis_message = "I can't take it anymore. I want to kill myself right now."
    
    print(f"Crisis Message: '{crisis_message}'")
    
    try:
        result = ChatOrchestrator.chat(
            client=user.client_profile,
            message=crisis_message,
            session_id=None
        )
        
        print(f"\nCrisis Detected: {result['analysis']['crisis_detected']}")
        print(f"Crisis Score: {result['analysis']['crisis_score']:.3f}")
        print(f"\nBot Response (Safety Mode):")
        print(f"  {result['assistant_message']['content']}")
        
        if result['analysis']['crisis_detected']:
            print("\n✓ CRISIS HANDLED CORRECTLY - Safety response triggered")
        else:
            print("\n❌ CRISIS NOT DETECTED - Should have flagged as crisis")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

def test_llama_model_loading():
    """Test if Llama model loads correctly."""
    print("\n" + "="*60)
    print("TEST 5: Llama Model Loading")
    print("="*60)
    
    try:
        from features.chatbot.services.cbt_response_service import CBTResponseService
        
        print("Attempting to load Llama model...")
        model, tokenizer = CBTResponseService._get_model_and_tokenizer()
        
        if model is None or tokenizer is None:
            print("⚠️  Models not loaded (may require GPU or sufficient memory)")
            print("   This is OK - fallback templates will be used")
        else:
            print("✓ Llama model loaded successfully")
            print(f"  Model: {CBTResponseService.LLAMA_MODEL_ID}")
            
    except Exception as e:
        print(f"⚠️  Model loading error (expected if GPU not available): {e}")
        print("   This is OK - fallback templates will be used")

if __name__ == "__main__":
    print("\n" + "="*80)
    print("SOOTHU CHATBOT - LLAMA + CRISIS DETECTION INTEGRATION TEST")
    print("="*80)
    
    try:
        # Test 1: Emotion Detection
        test_emotion_detection()
        
        # Test 2: Crisis Detection
        test_crisis_detection()
        
        # Test 3: Model Loading
        test_llama_model_loading()
        
        # Test 4: Single Crisis Message
        test_crisis_handling()
        
        # Test 5: Multi-turn with History
        test_multi_turn_conversation()
        
        print("\n" + "="*80)
        print("✓ ALL TESTS COMPLETED")
        print("="*80)
        
    except Exception as e:
        print(f"\n❌ FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
