from omnidimension import Client
import json

API_KEY = "qtz3SYq_zn1wGH8MHHMti4eg71h08AeR5I2fEOadBqw"
BASE_URL = "https://backend.omnidim.io/api/v1"

client = Client(api_key=API_KEY, base_url=BASE_URL)

print("=" * 80)
print("TESTING VOICES IN DETAIL")
print("=" * 80)

# Try different methods
print("\n1. Try list_voices with different params...")
try:
    result = client.providers.list_voices(page=1, page_size=100)
    print("Result structure:", type(result))
    print(json.dumps(result, indent=2, default=str))
except Exception as e:
    print(f"Error: {e}")

print("\n2. Try get_voice method...")
try:
    # Try getting a specific voice (common IDs)
    for voice_id in ["alloy", "shimmer", "nova", "echo"]:
        try:
            voice = client.providers.get_voice(voice_id)
            print(f"✅ Found voice: {voice_id}")
            print(json.dumps(voice, indent=2, default=str)[:500])
            break
        except:
            continue
except Exception as e:
    print(f"Error: {e}")

print("\n3. Check what TTS providers have voices...")
try:
    # Get TTS providers
    tts = client.providers.list_tts()
    print(f"TTS Providers: {[p['name'] for p in tts.get('tts', [])]}")
    
    # Try to get voices for each provider
    for provider in tts.get('tts', []):
        provider_name = provider['name']
        print(f"\n--- Checking {provider_name} ---")
        try:
            # Try making direct API call
            endpoint = f"/providers/voices?provider={provider_name}"
            result = client.get(endpoint)
            print(f"✅ {provider_name}: {len(result.get('data', []))} voices")
            if result.get('data'):
                print(f"Sample: {result['data'][0]}")
        except Exception as e:
            print(f"❌ {provider_name}: {e}")
            
except Exception as e:
    print(f"Error: {e}")

print("\n4. Try direct API endpoints...")
endpoints = [
    "/providers/voices",
    "/providers/voices/list",
    "/voices",
    "/tts/voices",
]

for endpoint in endpoints:
    try:
        result = client.get(endpoint)
        print(f"\n✅ {endpoint} works!")
        print(json.dumps(result, indent=2, default=str)[:1000])
    except Exception as e:
        print(f"❌ {endpoint}: {str(e)[:100]}")

print("\n" + "=" * 80)