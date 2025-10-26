# test_step1.py
import os

def test_project_structure():
    required_dirs = [
        'app',
        'app\\core', 
        'app\\models',
        'app\\services',
        'app\\utils',
        'app\\config',
        'app\\routes',
        'tests',
        'docker'
    ]
    
    required_files = [
        'app\\__init__.py',
        'app\\main.py',
        'requirements.txt'
    ]
    
    for directory in required_dirs:
        if os.path.exists(directory):
            print(f"✓ Directory exists: {directory}")
        else:
            print(f"✗ Missing directory: {directory}")
            return False
    
    for file in required_files:
        if os.path.exists(file):
            print(f"✓ File exists: {file}")
        else:
            print(f"✗ Missing file: {file}")
            return False
    
    # Test Python imports
    try:
        from app.main import app
        print("✓ FastAPI app imports successfully")
    except ImportError as e:
        print(f"✗ Import error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    if test_project_structure():
        print("\n🎉 STEP 1 COMPLETED SUCCESSFULLY!")
        print("Project structure is ready. You can proceed to Step 2.")
    else:
        print("\n❌ STEP 1 FAILED!")
        print("Please check the missing files/directories above.")