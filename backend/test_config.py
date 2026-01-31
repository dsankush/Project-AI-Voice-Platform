"""
Test configuration loading
"""
import sys
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

print("=" * 70)
print("🔍 Testing Configuration")
print("=" * 70)

# Check .env file
env_file = backend_dir / ".env"
print(f"\n📁 .env file: {env_file}")
print(f"📁 Exists: {env_file.exists()}")

if not env_file.exists():
    print("\n❌ ERROR: .env file not found!")
    print(f"   Create it at: {env_file}")
    sys.exit(1)

print(f"📁 Size: {env_file.stat().st_size} bytes")

print("\n" + "=" * 70)
print("📋 Loading Configuration...")
print("=" * 70)

try:
    from utils.config import settings
    
    print(f"\n✅ APP_NAME: {settings.APP_NAME}")
    print(f"✅ DATABASE_URL: {settings.DATABASE_URL[:60]}...")
    print(f"✅ OMNIDIM_API_KEY: {settings.OMNIDIM_API_KEY[:30]}...")
    print(f"✅ OMNIDIM_BASE_URL: {settings.OMNIDIM_BASE_URL}")
    print(f"✅ JWT_SECRET_KEY: {settings.JWT_SECRET_KEY[:30]}...")
    
    print("\n" + "=" * 70)
    print("🎉 SUCCESS! Configuration loaded correctly!")
    print("=" * 70)
    
except Exception as e:
    print(f"\n❌ ERROR loading configuration:")
    print(f"   {e}")
    print("\n" + "=" * 70)
    sys.exit(1)