#!/usr/bin/env python3
"""
Setup script for AI Resume Matcher & Interview Simulator
This script helps install dependencies and set up the application
"""

import subprocess
import sys
import os
import platform

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8 or higher is required")
        print(f"Current version: {version.major}.{version.minor}.{version.micro}")
        return False
    print(f"✅ Python version {version.major}.{version.minor}.{version.micro} is compatible")
    return True

def install_requirements():
    """Install required packages"""
    if not os.path.exists("requirements.txt"):
        print("❌ requirements.txt not found")
        return False
    
    return run_command("pip install -r requirements.txt", "Installing requirements")

def install_tf_keras():
    """Install tf-keras for Keras 3 compatibility"""
    return run_command("pip install tf-keras", "Installing tf-keras for Keras compatibility")

def create_directories():
    """Create necessary directories"""
    directories = ["outputs", "uploads", "static"]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✅ Created directory: {directory}")

def test_imports():
    """Test if critical imports work"""
    print("🔄 Testing imports...")
    try:
        import flask
        import transformers
        import sentence_transformers
        import pdfplumber
        print("✅ All critical imports successful")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def main():
    """Main setup function"""
    print("🎯 AI Resume Matcher & Interview Simulator Setup")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install requirements
    if not install_requirements():
        print("❌ Failed to install requirements")
        sys.exit(1)
    
    # Install tf-keras for Keras compatibility
    if not install_tf_keras():
        print("⚠️  Warning: tf-keras installation failed. You may need to install it manually.")
    
    # Create directories
    create_directories()
    
    # Test imports
    if not test_imports():
        print("❌ Some imports failed. Please check your installation.")
        sys.exit(1)
    
    print("\n🎉 Setup completed successfully!")
    print("\nTo run the application:")
    print("  python app.py")
    print("\nThen open your browser to: http://localhost:5000")
    print("\nIf you encounter any issues, check the README.md file for troubleshooting tips.")

if __name__ == "__main__":
    main()
