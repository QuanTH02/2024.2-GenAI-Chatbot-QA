#!/usr/bin/env python3
"""
Healthcare Chatbot Runner
This script starts both the FastAPI backend and Streamlit frontend.
"""

import subprocess
import sys
import time
import os
import threading
from pathlib import Path

def check_requirements():
    """Check if all requirements are met"""
    issues = []
    
    # Check .env file
    if not os.path.exists('.env'):
        issues.append("❌ Missing .env file - rename env_template.txt to .env and add your OpenAI API key")
    
    # Check if directories exist
    required_dirs = ['vectorstores', 'data/data_system', 'data/data_user']
    for dir_path in required_dirs:
        if not Path(dir_path).exists():
            issues.append(f"❌ Missing directory: {dir_path}")
    
    return issues

def run_backend():
    """Run FastAPI backend"""
    print("🚀 Starting FastAPI backend on http://127.0.0.1:8001")
    try:
        subprocess.run([sys.executable, "main.py"], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Backend stopped")
    except Exception as e:
        print(f"❌ Backend error: {e}")

def run_frontend():
    """Run Streamlit frontend"""
    print("🚀 Starting Streamlit frontend on http://localhost:8501")
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", "ui.py"], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Frontend stopped")
    except Exception as e:
        print(f"❌ Frontend error: {e}")

def main():
    print("🏥 Healthcare Chatbot Launcher")
    print("=" * 50)
    
    # Check requirements
    issues = check_requirements()
    if issues:
        print("⚠️  Setup Issues Found:")
        for issue in issues:
            print(f"   {issue}")
        print("\n💡 Run 'python setup.py' first to set up the environment")
        return
    
    print("✅ All requirements check passed!")
    print("🔄 Starting both backend and frontend...")
    print("\nNote: Keep this terminal open while using the chatbot")
    print("Press Ctrl+C to stop both services\n")
    
    # Start backend in a separate thread
    backend_thread = threading.Thread(target=run_backend, daemon=True)
    backend_thread.start()
    
    # Give backend time to start
    time.sleep(3)
    
    # Start frontend (this will block)
    run_frontend()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n🛑 Chatbot stopped. Goodbye! 👋")
        sys.exit(0) 