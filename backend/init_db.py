"""
Initialize database tables
Run this once to create all tables in your Neon database
"""
import sys
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from utils.database import init_db
from models import *  # Import all models

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 Voice Calling Platform - Database Initialization")
    print("=" * 60)
    
    try:
        init_db()
        print("=" * 60)
        print("✅ SUCCESS! All database tables created!")
        print("=" * 60)
        print("\n📋 Tables created:")
        print("   - users")
        print("   - teams")
        print("   - team_members")
        print("   - agents")
        print("   - calls")
        print("   - campaigns")
        print("   - recordings")
        print("   - cost_alerts")
        print("   - reports")
        print("   - scheduled_reports")
        print("\n🎉 Your database is ready to use!")
        
    except Exception as e:
        print("=" * 60)
        print(f"❌ ERROR: {str(e)}")
        print("=" * 60)
        print("\n💡 Troubleshooting tips:")
        print("   1. Check your DATABASE_URL in .env file")
        print("   2. Make sure you removed 'channel_binding=require'")
        print("   3. Verify your Neon database is active")
        print("   4. Check your internet connection")
        sys.exit(1)