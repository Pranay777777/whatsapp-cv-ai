# test_step2.py
import os
from app.config.settings import get_settings

def test_configuration():
    print("Testing configuration management...")
    
    # Test that settings can be loaded
    try:
        settings = get_settings()
        print("✓ Settings class loaded successfully")
        
        # Test that we have the expected attributes
        expected_attrs = [
            'APP_NAME', 'DEBUG', 'ENVIRONMENT',
            'TWILIO_ACCOUNT_SID', 'TWILIO_AUTH_TOKEN', 
            'GEMINI_API_KEY', 'DATABASE_URL'
        ]
        
        for attr in expected_attrs:
            if hasattr(settings, attr):
                print(f"✓ Setting available: {attr}")
            else:
                print(f"✗ Missing setting: {attr}")
                return False
                
        print(f"✓ Application name: {settings.APP_NAME}")
        return True
        
    except Exception as e:
        print(f"✗ Error loading settings: {e}")
        return False

def test_env_file():
    print("\nTesting environment file...")
    if os.path.exists('.env'):
        print("✓ .env file exists")
        return True
    else:
        print("⚠ .env file doesn't exist (you can create it later)")
        return True  # This is optional, so don't fail

if __name__ == "__main__":
    config_ok = test_configuration()
    env_ok = test_env_file()
    
    if config_ok:
        print("\n🎉 STEP 2 COMPLETED SUCCESSFULLY!")
        print("Configuration management is set up correctly.")
        print("Remember to update your .env file with actual API keys when needed.")
    else:
        print("\n❌ STEP 2 FAILED!")
        print("Please check the configuration files above.")
        