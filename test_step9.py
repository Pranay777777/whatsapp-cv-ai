# test_step9.py
import os
import sys

def test_step9():
    print("=== STEP 9: API ROUTES TEST ===")
    
    # Test 1: File structure
    print("1. Testing file structure...")
    required_files = [
        'app/routes/__init__.py',
        'app/routes/webhook.py',
        'app/routes/candidates.py'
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
        print("❌ Missing route files!")
        return False
    
    # Test 2: Route imports
    print("2. Testing route imports...")
    try:
        from app.routes import webhook, candidates
        print("   ✓ Route modules imported successfully")
        
        # Test that routers are defined
        if hasattr(webhook, 'router') and hasattr(candidates, 'router'):
            print("   ✓ Routers defined in both modules")
        else:
            print("   ✗ Routers not properly defined")
            return False
            
    except Exception as e:
        print(f"   ✗ Route import error: {e}")
        return False
    
    # Test 3: Webhook route endpoints
    print("3. Testing webhook route endpoints...")
    try:
        from app.routes.webhook import router as webhook_router
        
        # Check that endpoints are registered
        webhook_routes = [route for route in webhook_router.routes]
        webhook_paths = [route.path for route in webhook_routes]
        
        expected_webhook_paths = ['/whatsapp', '/test']
        for path in expected_webhook_paths:
            if any(path in route_path for route_path in webhook_paths):
                print(f"   ✓ Webhook endpoint found: {path}")
            else:
                print(f"   ✗ Webhook endpoint missing: {path}")
                return False
                
    except Exception as e:
        print(f"   ✗ Webhook route test failed: {e}")
        return False
    
    # Test 4: Candidates route endpoints
    print("4. Testing candidates route endpoints...")
    try:
        from app.routes.candidates import router as candidates_router
        
        # Check that endpoints are registered
        candidates_routes = [route for route in candidates_router.routes]
        candidates_paths = [route.path for route in candidates_routes]
        
        expected_candidate_paths = [
            '/', '/search', '/{candidate_id}', '/stats/count', '/recent/'
        ]
        for path in expected_candidate_paths:
            if any(path in route_path for route_path in candidates_paths):
                print(f"   ✓ Candidates endpoint found: {path}")
            else:
                print(f"   ✗ Candidates endpoint missing: {path}")
                return False
                
    except Exception as e:
        print(f"   ✗ Candidates route test failed: {e}")
        return False
    
    # Test 5: Route dependencies
    print("5. Testing route dependencies...")
    try:
        # Test that all required imports work
        from fastapi import Depends, HTTPException
        from sqlalchemy.orm import Session
        from app.core.database import get_db
        from app.services.database_service import DatabaseService
        from app.schemas.candidate import CandidateResponse, CandidateCreate
        
        print("   ✓ All route dependencies available")
        
    except Exception as e:
        print(f"   ✗ Route dependencies test failed: {e}")
        return False
    
    print("\n🎉 STEP 9 COMPLETED SUCCESSFULLY!")
    print("API routes are set up correctly!")
    print("Webhook and candidate management APIs are ready.")
    return True

if __name__ == "__main__":
    success = test_step9()
    if not success:
        print("\n❌ STEP 9 FAILED!")
        print("Please check the errors above.")