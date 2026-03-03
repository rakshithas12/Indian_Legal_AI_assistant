#!/usr/bin/env python3
"""
Quick Start Script for Indian Legal AI Assistant Web Interface
"""

import subprocess
import sys
import os

def check_dependencies():
    """Check if required dependencies are installed"""
    required_packages = ['flask', 'PyPDF2', 'python-docx', 'pyttsx3', 'werkzeug']
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'python-docx':
                import docx
            elif package == 'pyttsx3':
                import pyttsx3
            elif package == 'werkzeug':
                import werkzeug
            else:
                __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    return missing_packages

def install_dependencies(packages):
    """Install missing dependencies"""
    if packages:
        print(f"Installing missing packages: {', '.join(packages)}")
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install'] + packages)
            print("✅ Dependencies installed successfully!")
            return True
        except subprocess.CalledProcessError:
            print("❌ Failed to install dependencies. Please install manually:")
            print(f"pip install {' '.join(packages)}")
            return False
    return True

def create_uploads_folder():
    """Create uploads folder if it doesn't exist"""
    if not os.path.exists('uploads'):
        os.makedirs('uploads')
        print("✅ Created uploads folder")

def main():
    print("🚀 Indian Legal AI Assistant - Web Interface Setup")
    print("=" * 50)
    
    # Check dependencies
    missing = check_dependencies()
    if missing:
        print(f"⚠️  Missing dependencies: {', '.join(missing)}")
        if not install_dependencies(missing):
            return
    
    # Create necessary folders
    create_uploads_folder()
    
    # Start the web application
    print("\n🌐 Starting web interface...")
    print("📱 Open your browser and go to: http://localhost:5000")
    print("🎯 Ready for hackathon demonstration!")
    print("\n" + "=" * 50)
    
    try:
        from app import app
        app.run(debug=True, host='0.0.0.0', port=5000)
    except ImportError as e:
        print(f"❌ Error importing app: {e}")
        print("Make sure app.py is in the same directory")
    except Exception as e:
        print(f"❌ Error starting server: {e}")

if __name__ == "__main__":
    main()
