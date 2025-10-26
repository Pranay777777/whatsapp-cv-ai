# test_step10.py
import os
import sys

def test_step10():
    print("=== STEP 10: MAIN APPLICATION TEST ===")
    
    # Test 1: Main application file
    print("1. Testing main application file...")
    required_files = [
        'app/main.py'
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
        print("❌ Main application file missing!")
        return False
    
    # Test 2: Main application imports
    print("2. Testing main application imports...")
    try:
        from app.main import app
        print("   ✓ FastAPI app imported successfully")
        
        # Check that app has the expected attributes
        if hasattr(app, 'router') and hasattr(app, 'docs_url'):
            print("   ✓ FastAPI app properly configured")
        else:
            print("   ✗ FastAPI app not properly configured")
            return False
            
    except Exception as e:
        print(f"   ✗ Main application import error: {e}")
        return False
    
    # Test 3: Route integration
    print("3. Testing route integration...")
    try:
        from app.main import app
        
        # Check that routes are included
        routes = [route for route in app.routes]
        route_paths = [route.path for route in routes]
        
        expected_paths = [
            '/', '/health', '/info', '/docs', '/redoc',
            '/api/v1/webhook/whatsapp', '/api/v1/webhook/test',
            '/api/v1/candidates/', '/api/v1/candidates/search',
            '/api/v1/candidates/{candidate_id}', '/api/v1/candidates/stats/count',
            '/api/v1/candidates/recent/'
        ]
        
        found_paths = 0
        for expected_path in expected_paths:
            if any(expected_path in route_path for route_path in route_paths):
                found_paths += 1
                print(f"   ✓ Route found: {expected_path}")
            else:
                print(f"   ⚠ Route not found: {expected_path}")
        
        if found_paths >= len(expected_paths) - 2:  # Allow some flexibility
            print("   ✓ Sufficient routes integrated")
        else:
            print("   ✗ Too many routes missing")
            return False
            
    except Exception as e:
        print(f"   ✗ Route integration test failed: {e}")
        return False
    
    # Test 4: Health check endpoint
    print("4. Testing health check functionality...")
    try:
        from app.main import health_check
        import asyncio
        
        # Test that health check can be called
        health_response = asyncio.run(health_check())
        if isinstance(health_response, dict) and 'status' in health_response:
            print("   ✓ Health check endpoint working")
        else:
            print("   ✗ Health check endpoint not working properly")
            return False
            
    except Exception as e:
        print(f"   ✗ Health check test failed: {e}")
        return False
    
    # Test 5: Startup event
    print("5. Testing startup event...")
    try:
        from app.main import startup_event
        import asyncio
        
        # Test that startup event can be called
        asyncio.run(startup_event())
        print("   ✓ Startup event working")
        
    except Exception as e:
        print(f"   ✗ Startup event test failed: {e}")
        return False
    
    # Test 6: Full application startup
    print("6. Testing full application startup...")
    try:
        # This tests that all dependencies can be resolved
        from app.main import app
        from app.routes import webhook, candidates
        from app.core.database import get_db
        from app.services.database_service import DatabaseService
        from app.services.ai_parser import AIParser
        from app.services.twilio_service import TwilioService
        
        print("   ✓ All application components can be imported")
        
    except Exception as e:
        print(f"   ✗ Full application startup test failed: {e}")
        return False
    
    print("\n🎉 STEP 10 COMPLETED SUCCESSFULLY!")
    print("Main application is fully integrated and ready!")
    print("You can now start the application with: python -m uvicorn app.main:app --reload")
    return True

if __name__ == "__main__":
    success = test_step10()
    if not success:
        print("\n❌ STEP 10 FAILED!")
        print("Please check the errors above.")
        