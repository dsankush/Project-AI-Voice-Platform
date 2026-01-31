import requests
import json

API_KEY = "qtz3SYq_zn1wGH8MHHMti4eg71h08AeR5I2fEOadBqw"
BASE_URL = "https://api.omnidimension.com"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

print("=" * 80)
print("TESTING OMNIDIMENSION API")
print("=" * 80)

# Test 1: Get Voices
print("\n1. FETCHING VOICES...")
try:
    response = requests.get(f"{BASE_URL}/v1/voices", headers=headers, timeout=10)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        voices = response.json()
        print(f"Total voices: {len(voices) if isinstance(voices, list) else 'N/A'}")
        print("Sample response:")
        print(json.dumps(voices[:2] if isinstance(voices, list) else voices, indent=2))
    else:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Error: {e}")

# Test 2: Get Languages
print("\n2. FETCHING LANGUAGES...")
try:
    response = requests.get(f"{BASE_URL}/v1/languages", headers=headers, timeout=10)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        languages = response.json()
        print(f"Total languages: {len(languages) if isinstance(languages, list) else 'N/A'}")
        print("Sample response:")
        print(json.dumps(languages[:2] if isinstance(languages, list) else languages, indent=2))
    else:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Error: {e}")

# Test 3: Get Models
print("\n3. FETCHING AI MODELS...")
try:
    response = requests.get(f"{BASE_URL}/v1/models", headers=headers, timeout=10)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        models = response.json()
        print(f"Total models: {len(models) if isinstance(models, list) else 'N/A'}")
        print("Sample response:")
        print(json.dumps(models[:2] if isinstance(models, list) else models, indent=2))
    else:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Error: {e}")

# Test 4: Get TTS Providers
print("\n4. FETCHING TTS PROVIDERS...")
try:
    response = requests.get(f"{BASE_URL}/v1/tts-providers", headers=headers, timeout=10)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        tts = response.json()
        print(f"Total TTS providers: {len(tts) if isinstance(tts, list) else 'N/A'}")
        print("Sample response:")
        print(json.dumps(tts[:2] if isinstance(tts, list) else tts, indent=2))
    else:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Error: {e}")

# Test 5: Get STT Providers
print("\n5. FETCHING STT PROVIDERS...")
try:
    response = requests.get(f"{BASE_URL}/v1/stt-providers", headers=headers, timeout=10)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        stt = response.json()
        print(f"Total STT providers: {len(stt) if isinstance(stt, list) else 'N/A'}")
        print("Sample response:")
        print(json.dumps(stt[:2] if isinstance(stt, list) else stt, indent=2))
    else:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Error: {e}")

# Test 6: Check API Documentation endpoint
print("\n6. CHECKING API DOCUMENTATION...")
try:
    response = requests.get(f"{BASE_URL}/v1/docs", headers=headers, timeout=10)
    print(f"Status: {response.status_code}")
except Exception as e:
    print(f"Error: {e}")

print("\n" + "=" * 80)
print("TEST COMPLETE")
print("=" * 80)