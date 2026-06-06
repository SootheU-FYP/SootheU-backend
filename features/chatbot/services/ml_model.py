import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from peft import PeftModel
import os
import sys

try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
# =========================
# CONFIG
# =========================
BASE_MODEL_NAME = r"D:\huggingface\hub\models--mistralai--Mistral-7B-Instruct-v0.3\snapshots\c170c708c41dac9275d15a8fff4eca08d52bab71"
ADAPTER_PATH = "features/chatbot/outputs"

SYSTEM_PROMPT = """You are SootheU, a CBT mental health assistant.
Be supportive, empathetic, and practical.
Keep responses under 35 words."""

# =========================
# GLOBAL SINGLETONS
# =========================
_model = None
_tokenizer = None


# =========================
# HELPER FUNCTIONS
# =========================
def check_system_resources():
    """Check available RAM and warn if low"""
    if not HAS_PSUTIL:
        print("💾 psutil not installed, skipping RAM check")
        sys.stdout.flush()
        return None
    
    available_gb = psutil.virtual_memory().available / (1024**3)
    print(f"💾 Available RAM: {available_gb:.2f}GB")
    sys.stdout.flush()
    
    if available_gb < 3:
        print(f"❌ CRITICAL: Only {available_gb:.2f}GB RAM available!")
        print(f"   Close other applications to free up memory.")
        print(f"   Model loading requires at least 3.5GB (4-bit) or 7GB (8-bit)")
        sys.stdout.flush()
    elif available_gb < 5:
        print(f"⚠️  WARNING: Low RAM ({available_gb:.2f}GB). Will use 4-bit quantization.")
        print(f"   If this fails, close other applications and try again.")
        sys.stdout.flush()
    elif available_gb < 8:
        print(f"⚠️  WARNING: Moderate RAM ({available_gb:.2f}GB). Will use 8-bit quantization.")
        sys.stdout.flush()
    
    return available_gb


def validate_paths():
    """Validate that model and adapter paths exist"""
    print("🔍 Validating paths...")
    sys.stdout.flush()
    
    if not os.path.exists(BASE_MODEL_NAME):
        raise FileNotFoundError(f"Base model path not found: {BASE_MODEL_NAME}")
    print(f"✅ Base model path exists: {BASE_MODEL_NAME}")
    
    if not os.path.exists(ADAPTER_PATH):
        raise FileNotFoundError(f"Adapter path not found: {ADAPTER_PATH}")
    print(f"✅ Adapter path exists: {ADAPTER_PATH}")
    
    sys.stdout.flush()


# =========================
# LOAD MODEL ONCE ONLY
# =========================
def get_model():
    global _model, _tokenizer

    if _model is None or _tokenizer is None:

        print("🔥 Loading model for the first time...")
        sys.stdout.flush()

        # Validate paths first
        try:
            validate_paths()
        except FileNotFoundError as e:
            print(f"❌ {e}")
            sys.stdout.flush()
            raise

        # Check system resources
        available_ram = check_system_resources()

        device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"🔥 Using device: {device}")
        if device == "cuda":
            print(f"🔥 GPU VRAM: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f}GB")
        sys.stdout.flush()
        
        try:
            print("🔥 Loading tokenizer...")
            sys.stdout.flush()
            _tokenizer = AutoTokenizer.from_pretrained(
                BASE_MODEL_NAME,
                local_files_only=True,
            )
            print("✅ Tokenizer loaded")
            sys.stdout.flush()
        except Exception as e:
            print(f"❌ ERROR loading tokenizer: {e}")
            sys.stdout.flush()
            raise
  
        try:
            print(f"🔥 Preparing model loading on {device}...")
            sys.stdout.flush()
            
            if device == "cpu":
                # For CPU: Use quantization to fit in memory
                print("🔥 CPU detected - checking available RAM...")
                sys.stdout.flush()
                
                # If low RAM, use 4-bit, otherwise use 8-bit
                use_4bit = available_ram and available_ram < 5
                
                if use_4bit:
                    print(f"🔥 Low RAM detected ({available_ram:.2f}GB) - using 4-bit quantization...")
                    bnb_config = BitsAndBytesConfig(
                        load_in_4bit=True,
                        bnb_4bit_compute_dtype=torch.float32,
                        bnb_4bit_use_double_quant=False,
                        bnb_4bit_quant_type="nf4",
                    )
                    print("🔥 Loading base model with 4-bit quantization (this may take 3-8 minutes)...")
                else:
                    print(f"🔥 Sufficient RAM ({available_ram:.2f}GB) - using 8-bit quantization...")
                    bnb_config = BitsAndBytesConfig(
                        load_in_8bit=True,
                        llm_int8_enable_fp32_cpu_offload=True,
                    )
                    print("🔥 Loading base model with 8-bit quantization (this may take 2-5 minutes)...")
                
                sys.stdout.flush()
                
                base_model = AutoModelForCausalLM.from_pretrained(
                    BASE_MODEL_NAME,
                    local_files_only=True,
                    quantization_config=bnb_config,
                    device_map="cpu",
                )
                print(f"✅ Base model loaded on CPU (quantized)")
                
            else:
                # For CUDA: Use float16
                print(f"🔥 GPU detected - using float16 precision...")
                sys.stdout.flush()
                
                base_model = AutoModelForCausalLM.from_pretrained(
                    BASE_MODEL_NAME,
                    local_files_only=True,
                    dtype=torch.float16,
                    device_map="cuda",
                )
                print(f"✅ Base model loaded on CUDA (float16)")
            
            sys.stdout.flush()
            
        except RuntimeError as e:
            error_msg = str(e).lower()
            if "out of memory" in error_msg:
                print(f"❌ OUT OF MEMORY: {e}")
                if available_ram:
                    print(f"   Need at least 10GB RAM. Available: {available_ram:.2f}GB")
            else:
                print(f"❌ RUNTIME ERROR loading base model: {e}")
            sys.stdout.flush()
            raise
        except Exception as e:
            print(f"❌ ERROR loading base model:")
            print(f"   Type: {type(e).__name__}")
            print(f"   Message: {e}")
            import traceback
            traceback.print_exc()
            sys.stdout.flush()
            raise

        try:
            print("🔥 Loading adapter...")
            sys.stdout.flush()
            _model = PeftModel.from_pretrained(
                base_model,
                ADAPTER_PATH,
            )
            print("✅ Adapter loaded")
            sys.stdout.flush()
        except Exception as e:
            print(f"❌ ERROR loading adapter: {e}")
            import traceback
            traceback.print_exc()
            sys.stdout.flush()
            raise

        # Ensure model is on correct device
        _model = _model.to(device)
        _model.eval()

        print("✅ Model loaded successfully and in eval mode")
        sys.stdout.flush()

    return _model, _tokenizer


# =========================
# GENERATION FUNCTION
# =========================
def generate_cbt_response(
    message_text: str,
    emotion: str,
    mood_bucket: str,
):

    model, tokenizer = get_model()

    prompt = f"""
User message: {message_text}
Detected emotion: {emotion}
Mood level: {mood_bucket}

Respond in a CBT-style supportive, short response.
"""

    formatted_prompt = (
        f"<|start_header_id|>system<|end_header_id|>"
        f"{SYSTEM_PROMPT}"
        f"<|eot_id|>"
        f"<|start_header_id|>user<|end_header_id|>"
        f"{prompt}"
        f"<|eot_id|>"
    )

    device = next(model.parameters()).device
    print(f"🔥 Generating response on device: {device}")
    sys.stdout.flush()

    try:
        print("🔥 Tokenizing input...")
        sys.stdout.flush()
        
        inputs = tokenizer(
            formatted_prompt,
            return_tensors="pt",
            truncation=True,
            max_length=1024,
        )

        inputs = {k: v.to(device) for k, v in inputs.items()}
        
        print(f"🔥 Input tokens: {inputs['input_ids'].shape[1]}")
        print("🔥 Generating response (this may take 10-30 seconds on CPU)...")
        sys.stdout.flush()

        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=80,
                do_sample=True,
                temperature=0.7,
                top_p=0.9,
                pad_token_id=tokenizer.eos_token_id,
            )

        input_len = inputs["input_ids"].shape[1]

        response = tokenizer.decode(
            outputs[0][input_len:],
            skip_special_tokens=True,
        )

        print(f"✅ Response generated: {len(response)} chars")
        sys.stdout.flush()
        return response.strip()
    
    except RuntimeError as e:
        error_msg = str(e).lower()
        if "out of memory" in error_msg or "cuda" in error_msg:
            print(f"❌ Memory Error during inference: {e}")
            if device.type == "cuda":
                torch.cuda.empty_cache()
                print("🔥 GPU cache cleared")
            sys.stdout.flush()
            raise RuntimeError(f"Model inference failed - memory error: {str(e)}")
        else:
            print(f"❌ Runtime error during generation: {e}")
            sys.stdout.flush()
            raise
    except Exception as e:
        print(f"❌ Unexpected error during generation: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        sys.stdout.flush()
        raise