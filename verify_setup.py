#!/usr/bin/env python3
"""
Setup Verification Script
Run this to verify your installation is correct.
"""

import sys
import importlib
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def check_python_version():
    """Check Python version"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 10:
        print(f"✅ Python version: {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"❌ Python version: {version.major}.{version.minor}.{version.micro} (Need 3.10+)")
        return False

def check_package(package_name, import_name=None):
    """Check if a package is installed"""
    if import_name is None:
        import_name = package_name
    
    try:
        importlib.import_module(import_name)
        print(f"✅ {package_name} installed")
        return True
    except ImportError:
        print(f"❌ {package_name} not installed")
        return False

def check_project_structure():
    """Check if project structure is correct"""
    required_dirs = [
        'src',
        'src/core',
        'src/models',
        'src/api',
        'ui',
        'tests',
        'docs',
        'ibm-bob-reports'
    ]
    
    required_files = [
        'src/main.py',
        'src/core/rules_engine.py',
        'src/core/ai_analyzer.py',
        'src/core/decision_engine.py',
        'src/core/llm_adapter.py',
        'src/models/schemas.py',
        'ui/app.py',
        'requirements.txt',
        'README.md'
    ]
    
    all_good = True
    
    for dir_path in required_dirs:
        if os.path.isdir(dir_path):
            print(f"✅ Directory exists: {dir_path}")
        else:
            print(f"❌ Directory missing: {dir_path}")
            all_good = False
    
    for file_path in required_files:
        if os.path.isfile(file_path):
            print(f"✅ File exists: {file_path}")
        else:
            print(f"❌ File missing: {file_path}")
            all_good = False
    
    return all_good

def check_ibm_credentials():
    """Check if IBM watsonx.ai credentials are configured"""
    api_key = os.getenv("IBM_API_KEY")
    project_id = os.getenv("IBM_PROJECT_ID")
    
    if api_key and project_id:
        print("✅ IBM watsonx.ai credentials configured")
        return True
    else:
        print("⚠️  IBM watsonx.ai credentials not found in environment")
        print("   Set IBM_API_KEY and IBM_PROJECT_ID in .env file")
        return False

def test_imports():
    """Test if core modules can be imported"""
    try:
        from src.core.rules_engine import RulesEngine
        from src.core.ai_analyzer import AIAnalyzer
        from src.core.decision_engine import DecisionEngine
        from src.core.llm_adapter import LLMAdapter, SecurityAnalysisLLM
        print("✅ All core modules can be imported")
        return True
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False

def test_basic_functionality():
    """Test basic functionality"""
    try:
        from src.core.rules_engine import RulesEngine
        from src.core.ai_analyzer import AIAnalyzer
        from src.core.decision_engine import DecisionEngine
        from src.core.llm_adapter import SecurityAnalysisLLM
        
        # Test rules engine
        rules = RulesEngine()
        signals = rules.analyze("What is the weather?")
        assert signals['signal_count'] == 0
        print("✅ Rules Engine working")
        
        # Test AI analyzer with IBM watsonx.ai
        # Note: This requires valid IBM credentials
        try:
            security_llm = SecurityAnalysisLLM()
            analyzer = AIAnalyzer(llm_client=security_llm)
            print("✅ AI Analyzer initialized with IBM watsonx.ai")
        except ValueError as e:
            print(f"⚠️  AI Analyzer requires IBM credentials: {e}")
            print("   Skipping AI analysis test")
            return True  # Don't fail if credentials missing
        except ImportError as e:
            print(f"⚠️  IBM Watson ML SDK not installed: {e}")
            print("   Run: pip install ibm-watson-machine-learning")
            return True  # Don't fail if SDK missing
        
        # Test decision engine
        decision = DecisionEngine()
        print("✅ Decision Engine working")
        
        return True
    except Exception as e:
        print(f"❌ Functionality test failed: {e}")
        return False

def main():
    """Run all checks"""
    print("=" * 60)
    print("AI Prompt Security Gateway - Setup Verification")
    print("=" * 60)
    print()
    
    checks = []
    
    print("1. Checking Python version...")
    checks.append(check_python_version())
    print()
    
    print("2. Checking required packages...")
    packages = [
        ('fastapi', 'fastapi'),
        ('uvicorn', 'uvicorn'),
        ('pydantic', 'pydantic'),
        ('streamlit', 'streamlit'),
        ('requests', 'requests'),
        ('ibm-watson-machine-learning', 'ibm_watson_machine_learning')
    ]
    for pkg_name, import_name in packages:
        checks.append(check_package(pkg_name, import_name))
    print()
    
    print("3. Checking project structure...")
    checks.append(check_project_structure())
    print()
    
    print("4. Checking IBM watsonx.ai credentials...")
    check_ibm_credentials()  # Don't fail if missing
    print()
    
    print("5. Testing module imports...")
    checks.append(test_imports())
    print()
    
    print("6. Testing basic functionality...")
    checks.append(test_basic_functionality())
    print()
    
    print("=" * 60)
    if all(checks):
        print("✅ ALL CHECKS PASSED!")
        print()
        print("Your setup is complete. You can now run:")
        print("  1. Backend: python -m uvicorn src.main:app --reload --port 8000")
        print("  2. UI: streamlit run ui/app.py")
        print()
        print("Note: Ensure IBM watsonx.ai credentials are set in .env file")
    else:
        print("❌ SOME CHECKS FAILED")
        print()
        print("Please fix the issues above and run this script again.")
        print("If you need help, check QUICKSTART.md or README.md")
    print("=" * 60)

if __name__ == "__main__":
    main()

# Made with Bob
