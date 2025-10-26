# test_step7.py
import os
import sys

def test_step7():
    print("=== STEP 7: TWILIO WEBHOOK HANDLER TEST ===")
    
    # Test 1: File structure
    print("1. Testing file structure...")
    required_files = [
        'app/services/twilio_service.py'
    ]
    
    all_files_exist = True
    for file in required_files:
        file_path = file.replace('/', '\\')
        if os.path.exists(file_path):
            print(f"   ✓ {file}")
        else:
            print(f"   ✗ {file}")
            all_files_exist = False
    
    if not all_files_exist:
        print("❌ Missing Twilio service file!")
        return False
    
    # Test 2: Twilio service imports
    print("2. Testing Twilio service imports...")
    try:
        from app.services.twilio_service import TwilioService
        print("   ✓ TwilioService imported successfully")
    except Exception as e:
        print(f"   ✗ Import error: {e}")
        return False
    
    # Test 3: Twilio service initialization
    print("3. Testing Twilio service initialization...")
    try:
        service = TwilioService()
        print("   ✓ TwilioService initialized successfully")
    except Exception as e:
        print(f"   ✗ TwilioService initialization failed: {e}")
        return False
    
    # Test 4: Message parsing
    print("4. Testing message parsing...")
    try:
        service = TwilioService()
        
        # Test with text message
        text_message_data = {
            'MessageSid': 'SM1234567890',
            'From': 'whatsapp:+1234567890',
            'Body': 'Hello, here is my CV',
            'NumMedia': '0'
        }
        
        parsed_text = service.parse_incoming_message(text_message_data)
        if (parsed_text['from_number'] == '+1234567890' and 
            parsed_text['message_body'] == 'Hello, here is my CV' and
            not parsed_text['has_media']):
            print("   ✓ Text message parsing working")
        else:
            print("   ✗ Text message parsing not working")
            return False
        
        # Test with media message
        media_message_data = {
            'MessageSid': 'SM1234567891',
            'From': 'whatsapp:+1234567890',
            'Body': '',
            'NumMedia': '1',
            'MediaUrl0': 'https://example.com/file.pdf',
            'MediaContentType0': 'application/pdf'
        }
        
        parsed_media = service.parse_incoming_message(media_message_data)
        if (parsed_media['has_media'] and 
            parsed_media['media_url'] == 'https://example.com/file.pdf' and
            parsed_media['media_content_type'] == 'application/pdf'):
            print("   ✓ Media message parsing working")
        else:
            print("   ✗ Media message parsing not working")
            return False
            
    except Exception as e:
        print(f"   ✗ Message parsing test failed: {e}")
        return False
    
    # Test 5: Message template methods
    print("5. Testing message templates...")
    try:
        service = TwilioService()
        
        # Test that methods exist and can be called
        methods_to_test = [
            'send_welcome_message',
            'send_processing_message', 
            'send_success_message',
            'send_error_message'
        ]
        
        for method_name in methods_to_test:
            method = getattr(service, method_name)
            if callable(method):
                print(f"   ✓ {method_name} method available")
            else:
                print(f"   ✗ {method_name} method not callable")
                return False
                
    except Exception as e:
        print(f"   ✗ Message templates test failed: {e}")
        return False
    
    # Test 6: Request validation structure
    print("6. Testing request validation structure...")
    try:
        service = TwilioService()
        
        # Test that validation method exists
        if hasattr(service, 'validate_request') and callable(service.validate_request):
            print("   ✓ Request validation method available")
        else:
            print("   ✗ Request validation method missing")
            return False
            
        # Test media download method
        if hasattr(service, 'download_media') and callable(service.download_media):
            print("   ✓ Media download method available")
        else:
            print("   ✗ Media download method missing")
            return False
            
    except Exception as e:
        print(f"   ✗ Request validation test failed: {e}")
        return False
    
    print("\n🎉 STEP 7 COMPLETED SUCCESSFULLY!")
    print("Twilio webhook handler is set up correctly!")
    print("Note: Actual Twilio functionality requires valid credentials in .env")
    return True

if __name__ == "__main__":
    success = test_step7()
    if not success:
        print("\n❌ STEP 7 FAILED!")
        print("Please check the errors above.")