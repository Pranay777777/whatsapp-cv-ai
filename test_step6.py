# test_step6.py
import os
import sys

def test_step6():
    print("=== STEP 6: AI INTEGRATION TEST ===")
    
    # Test 1: File structure
    print("1. Testing file structure...")
    required_files = [
        'app/services/__init__.py',
        'app/services/ai_parser.py'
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
        print("❌ Missing service files!")
        return False
    
    # Test 2: AI Parser imports
    print("2. Testing AI Parser imports...")
    try:
        from app.services.ai_parser import AIParser
        print("   ✓ AIParser imported successfully")
    except Exception as e:
        print(f"   ✗ Import error: {e}")
        return False
    
    # Test 3: AI Parser initialization
    print("3. Testing AI Parser initialization...")
    try:
        parser = AIParser()
        print("   ✓ AIParser initialized successfully")
        
        # Check if model is available (may not be if API key is missing)
        if parser.model:
            print("   ✓ Gemini AI model loaded")
        else:
            print("   ⚠ Gemini AI model not loaded (API key may be missing)")
            
    except Exception as e:
        print(f"   ✗ AIParser initialization failed: {e}")
        return False
    
    # Test 4: Prompt building
    print("4. Testing prompt building...")
    try:
        parser = AIParser()
        sample_text = "John Doe, Software Engineer, Python, Java, 5 years experience."
        prompt = parser._build_extraction_prompt(sample_text)
        
        if "John Doe" in prompt and "JSON" in prompt:
            print("   ✓ Prompt building working correctly")
        else:
            print("   ✗ Prompt building not working properly")
            return False
            
    except Exception as e:
        print(f"   ✗ Prompt building test failed: {e}")
        return False
    
    # Test 5: Confidence calculation
    print("5. Testing confidence calculation...")
    try:
        parser = AIParser()
        
        # Test with complete data
        complete_data = {
            "full_name": "John Doe",
            "email": "john@example.com",
            "phone_number": "+1234567890",
            "skills": ["Python", "Java"],
            "experience_years": 5.0,
            "education": [{"degree": "BS", "institution": "University"}],
            "current_company": "Tech Corp",
            "current_position": "Engineer",
            "location": "City",
            "summary": "Experienced developer"
        }
        
        confidence = parser._calculate_confidence(complete_data)
        print(f"   ✓ Confidence calculation working: {confidence}%")
        
        # Test with empty data
        empty_data = parser._get_empty_candidate_data()
        empty_confidence = parser._calculate_confidence(empty_data)
        print(f"   ✓ Empty data confidence: {empty_confidence}%")
        
        if 0 <= confidence <= 100 and 0 <= empty_confidence <= 100:
            print("   ✓ Confidence scores within valid range")
        else:
            print("   ✗ Confidence scores out of range")
            return False
            
    except Exception as e:
        print(f"   ✗ Confidence calculation test failed: {e}")
        return False
    
    # Test 6: Schema compliance
    print("6. Testing schema compliance...")
    try:
        parser = AIParser()
        
        # Test with incomplete data
        incomplete_data = {
            "full_name": "Jane Smith",
            "email": "jane@example.com"
            # Missing other fields
        }
        
        compliant_data = parser._ensure_schema_compliance(incomplete_data)
        
        # Check that all required fields are present
        required_fields = ["skills", "education", "experience_years"]
        for field in required_fields:
            if field in compliant_data:
                print(f"   ✓ Field '{field}' added to incomplete data")
            else:
                print(f"   ✗ Field '{field}' missing from compliant data")
                return False
                
        print("   ✓ Schema compliance working correctly")
        
    except Exception as e:
        print(f"   ✗ Schema compliance test failed: {e}")
        return False
    
    print("\n🎉 STEP 6 COMPLETED SUCCESSFULLY!")
    print("AI integration is set up correctly!")
    print("Note: Actual AI parsing requires a valid GEMINI_API_KEY in your .env file")
    return True

if __name__ == "__main__":
    success = test_step6()
    if not success:
        print("\n❌ STEP 6 FAILED!")
        print("Please check the errors above.")