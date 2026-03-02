#!/usr/bin/env python3
"""
Setup Verification Script
Checks if all dependencies are installed and project is ready to run
"""
import sys
import os

def check_python_version():
    """Check Python version"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ required. Current:", sys.version)
        return False
    print(f"✓ Python {version.major}.{version.minor}.{version.micro}")
    return True

def check_dependency(module_name, package_name=None):
    """Check if a Python module is available"""
    if package_name is None:
        package_name = module_name
    
    try:
        __import__(module_name)
        print(f"✓ {package_name} installed")
        return True
    except ImportError:
        print(f"❌ {package_name} NOT installed. Run: pip3 install {package_name}")
        return False

def check_file_exists(filepath):
    """Check if a file exists"""
    if os.path.exists(filepath):
        print(f"✓ {filepath} exists")
        return True
    else:
        print(f"❌ {filepath} NOT found")
        return False

def main():
    print("=" * 60)
    print("BioPoly-ML Setup Verification")
    print("=" * 60)
    print()
    
    all_ok = True
    
    # Check Python version
    print("1. Checking Python version...")
    if not check_python_version():
        all_ok = False
    print()
    
    # Check core dependencies
    print("2. Checking core dependencies...")
    dependencies = [
        ('fastapi', 'fastapi'),
        ('uvicorn', 'uvicorn'),
        ('pydantic', 'pydantic'),
        ('motor', 'motor'),
        ('pymongo', 'pymongo'),
        ('pandas', 'pandas'),
        ('numpy', 'numpy'),
    ]
    
    for module, package in dependencies:
        if not check_dependency(module, package):
            all_ok = False
    print()
    
    # Check ML dependencies
    print("3. Checking ML dependencies...")
    ml_dependencies = [
        ('sklearn', 'scikit-learn'),
        ('joblib', 'joblib'),
    ]
    
    ml_ok = True
    for module, package in ml_dependencies:
        if not check_dependency(module, package):
            ml_ok = False
            all_ok = False
    
    if not ml_ok:
        print("\n⚠️  ML dependencies missing. Install with:")
        print("   pip3 install scikit-learn joblib")
    print()
    
    # Check project structure
    print("4. Checking project structure...")
    files_to_check = [
        'server.py',
        'database.py',
        'services/ml_predictor.py',
        'services/model_trainer.py',
        'services/dataset_generator.py',
        'routes/predictions.py',
        'models/prediction_models.py',
    ]
    
    for filepath in files_to_check:
        if not check_file_exists(filepath):
            all_ok = False
    print()
    
    # Check if models are trained
    print("5. Checking ML models...")
    model_files = [
        'models/saved_models/yield_model.pkl',
        'models/saved_models/molecular_weight_model.pkl',
        'models/saved_models/viscosity_model.pkl',
    ]
    
    models_exist = all(os.path.exists(f) for f in model_files)
    if models_exist:
        print("✓ ML models are trained")
    else:
        print("⚠️  ML models not trained. Run: python3 train_models.py")
    print()
    
    # Summary
    print("=" * 60)
    if all_ok:
        print("✓ All checks passed! Project is ready to run.")
        print("\nNext steps:")
        print("1. Start backend: MONGO_URL=mongodb://localhost:27017 DB_NAME=biopolyml python3 -m uvicorn server:app --reload")
        print("2. Start frontend: cd ../frontend && npm start")
    else:
        print("❌ Some checks failed. Please fix the issues above.")
        print("\nQuick fix:")
        print("  pip3 install -r requirements.txt")
        if not models_exist:
            print("  python3 train_models.py")
    print("=" * 60)
    
    return 0 if all_ok else 1

if __name__ == "__main__":
    sys.exit(main())

