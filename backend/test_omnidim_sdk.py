from omnidimension import Client, APIError
import json

API_KEY = "qtz3SYq_zn1wGH8MHHMti4eg71h08AeR5I2fEOadBqw"
BASE_URL = "https://backend.omnidim.io/api/v1"  # CORRECT URL

client = Client(api_key=API_KEY, base_url=BASE_URL)

print("=" * 80)
print("TESTING OMNIDIMENSION SDK - CORRECT BASE URL")
print("=" * 80)

# Test 1: List ALL providers info
print("\n1. LISTING ALL PROVIDERS...")
try:
    all_providers = client.providers.list_all()
    print(f"✅ Success!")
    print(json.dumps(all_providers, indent=2, default=str)[:5000])
except Exception as e:
    print(f"❌ Error: {e}")

# Test 2: List Voices
print("\n\n2. LISTING VOICES...")
try:
    voices = client.providers.list_voices(page=1, page_size=50)
    print(f"✅ Success! Found {len(voices.get('data', []))} voices")
    
    # Show first 3 voices
    for i, voice in enumerate(voices.get('data', [])[:3]):
        print(f"\n--- Voice {i+1} ---")
        print(f"ID: {voice.get('id')}")
        print(f"Name: {voice.get('name')}")
        print(f"Provider: {voice.get('provider')}")
        print(f"Language: {voice.get('language')}")
        print(f"Gender: {voice.get('gender')}")
        print(f"Description: {voice.get('description', 'N/A')}")
        
    # Count languages
    languages = set()
    for voice in voices.get('data', []):
        if voice.get('language'):
            languages.add(voice.get('language'))
    print(f"\n📊 Total unique languages: {len(languages)}")
    print(f"Languages: {sorted(languages)}")
    
except Exception as e:
    print(f"❌ Error: {e}")

# Test 3: List LLMs
print("\n\n3. LISTING LLM MODELS...")
try:
    llms = client.providers.list_llms()
    print(f"✅ Success! Found {len(llms.get('data', []))} models")
    
    # Show first 3 models
    for i, model in enumerate(llms.get('data', [])[:3]):
        print(f"\n--- Model {i+1} ---")
        print(f"ID: {model.get('id')}")
        print(f"Name: {model.get('name')}")
        print(f"Provider: {model.get('provider')}")
        print(f"Description: {model.get('description', 'N/A')}")
        
except Exception as e:
    print(f"❌ Error: {e}")

# Test 4: List TTS Providers
print("\n\n4. LISTING TTS PROVIDERS...")
try:
    tts = client.providers.list_tts()
    print(f"✅ Success!")
    print(json.dumps(tts, indent=2, default=str)[:2000])
except Exception as e:
    print(f"❌ Error: {e}")

# Test 5: List STT Providers
print("\n\n5. LISTING STT PROVIDERS...")
try:
    stt = client.providers.list_stt()
    print(f"✅ Success!")
    print(json.dumps(stt, indent=2, default=str)[:2000])
except Exception as e:
    print(f"❌ Error: {e}")

print("\n" + "=" * 80)
print("TEST COMPLETE - Save this output!")
print("=" * 80)