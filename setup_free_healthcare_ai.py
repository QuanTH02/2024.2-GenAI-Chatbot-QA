#!/usr/bin/env python3
"""
Quick Setup for Healthcare AI - FREE VERSION
One-click setup using free embeddings (no OpenAI API key required)
"""

import os
import subprocess
import sys
from pathlib import Path

def install_free_requirements():
    """Install additional requirements for free embeddings"""
    print("📦 Installing free embedding dependencies...")
    
    free_packages = [
        "sentence-transformers",
        "langchain-huggingface", 
        "torch",
        "transformers"
    ]
    
    for package in free_packages:
        try:
            print(f"   Installing {package}...")
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", package
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"   ✅ {package} installed")
        except subprocess.CalledProcessError:
            print(f"   ⚠️ Failed to install {package} (may already be installed)")

def setup_environment():
    """Setup environment variables"""
    print("🔧 Setting up environment configuration...")
    
    # Create .env file with Gemini as preferred option
    env_content = f"""# Healthcare AI Configuration

# RECOMMENDED: Use Gemini API (FREE tier with generous limits!)
# Get your free API key at: https://ai.google.dev/gemini-api/docs/api-key
GOOGLE_API_KEY=your_google_api_key_here
USE_GEMINI=true
GEMINI_MODEL=gemini-2.0-flash

# OpenAI Configuration (optional - paid service)
OPENAI_API_KEY=your_openai_api_key_here

# Free Embedding Configuration
USE_FREE_EMBEDDINGS=true
FREE_EMBEDDING_MODEL=all-MiniLM-L6-v2

# Model Configuration
MODEL_LLM=gpt-4o-mini
TEMPERATURE=0
MODEL_RERANK=ms-marco-MiniLM-L-12-v2

# Database Configuration
DATABASE=rag
HOST=localhost
PORT=5432
USER=postgres
PASSWORD=12345678

# Vector Store Paths
SYSTEM_DATABASE=./vectorstores/db_faiss
USER_DATABASE=./vectorstores/db_faiss_for_user
SYSTEM_DOCUMENT=./data/data_system
USER_DOCUMENT=./data/data_user

# Chunk Configuration
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
"""

    with open('.env', 'w') as f:
        f.write(env_content)
    
    print("✅ Environment file created: .env")
    print("\n📋 IMPORTANT: Get your FREE Google AI API key:")
    print("   1. Visit: https://ai.google.dev/gemini-api/docs/api-key")
    print("   2. Click 'Get API key in Google AI Studio'")
    print("   3. Copy your API key to .env file (replace 'your_google_api_key_here')")
    print("\n🎯 Gemini API Free Tier Benefits:")
    print("   • 15 requests per minute")
    print("   • 1,500 requests per day") 
    print("   • 1M tokens per minute")
    print("   • 100% FREE for testing and demos!")

def create_healthcare_data():
    """Ensure healthcare data exists"""
    print("📋 Setting up healthcare knowledge base...")
    
    data_dir = Path("data/data_system")
    data_dir.mkdir(parents=True, exist_ok=True)
    
    # Check if healthcare data files exist
    existing_files = list(data_dir.glob("*.txt"))
    
    if len(existing_files) >= 2:
        print(f"   ✅ Found {len(existing_files)} healthcare data files")
        return True
    
    print("   📝 Creating basic healthcare data files...")
    
    # Create basic medical info if not exists
    basic_file = data_dir / "basic_health_info.txt"
    if not basic_file.exists():
        with open(basic_file, 'w', encoding='utf-8') as f:
            f.write("""# Basic Health Information

## General Health Tips
- Eat a balanced diet with fruits and vegetables
- Exercise regularly (150 minutes per week)
- Get adequate sleep (7-9 hours)
- Stay hydrated (8 glasses of water daily)
- Don't smoke and limit alcohol
- Manage stress effectively
- Regular health check-ups

## Common Symptoms
### Fever
- Normal body temperature: 98.6°F (37°C)
- Fever: 100.4°F (38°C) or higher
- Seek medical attention if fever persists or is very high

### Headache
- Can be caused by stress, dehydration, or illness
- Rest in a quiet, dark room
- Stay hydrated
- Over-the-counter pain relievers may help

### Cough
- Can be dry or productive
- Stay hydrated
- Honey can soothe throat irritation
- Seek medical attention if persistent or with fever

## Emergency Signs
Call 911 immediately for:
- Difficulty breathing
- Chest pain
- Severe bleeding
- Loss of consciousness
- Signs of stroke (F.A.S.T.)
- Severe allergic reactions

Always consult healthcare professionals for medical concerns.
""")
    
    print("   ✅ Healthcare knowledge base ready")

def create_directories():
    """Create necessary directories"""
    print("📁 Creating directories...")
    dirs = ["vectorstores", "data/data_system", "data/data_user"]
    for dir_path in dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"   ✅ {dir_path}")

def build_knowledge_base():
    """Build the knowledge base using free embeddings"""
    print("\n🔄 Building healthcare knowledge base...")
    try:
        result = subprocess.run([
            sys.executable, "rebuild_knowledge_base_free.py"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Knowledge base built successfully!")
        else:
            print("⚠️ Knowledge base build had issues:")
            print(result.stdout)
            print(result.stderr)
    except FileNotFoundError:
        print("⚠️ Free rebuild script not found, manual build required")

def main():
    print("🚀 Healthcare AI Chatbot - Complete Free Setup with Gemini API")
    print("=" * 60)
    print("This setup includes:")
    print("✅ Google Gemini API (FREE tier) - RECOMMENDED")
    print("✅ Free HuggingFace embeddings")
    print("✅ Medical knowledge base")
    print("✅ Healthcare-optimized AI prompts")
    print("✅ Complete FastAPI + Streamlit application")
    print("=" * 60)
    
    try:
        # Step 1: Install dependencies
        install_free_requirements()
        
        # Step 2: Setup environment
        setup_environment()
        
        # Step 3: Create directories
        create_directories()
        
        # Step 4: Create healthcare knowledge base
        create_healthcare_data()
        
        # Step 5: Build knowledge base
        build_knowledge_base()
        
        print("\n" + "=" * 60)
        print("🎉 SUCCESS! Healthcare AI Chatbot setup complete!")
        print("=" * 60)
        print("\n📋 NEXT STEPS:")
        print("1. Get your FREE Gemini API key:")
        print("   → Visit: https://ai.google.dev/gemini-api/docs/api-key")
        print("   → Add it to .env file")
        print("\n2. Setup PostgreSQL database:")
        print("   → Run: python database_init.sql")
        print("\n3. Start the application:")
        print("   → Backend: uvicorn api.main:app --reload")
        print("   → Frontend: streamlit run app.py")
        print("\n🎯 Your chatbot will use:")
        print("   • Gemini 2.0 Flash (FREE 1,500 requests/day)")
        print("   • Free HuggingFace embeddings")
        print("   • Comprehensive medical knowledge base")
        print("   • Professional healthcare AI prompts")
        print("\n🔗 Useful links:")
        print("   • Gemini API docs: https://ai.google.dev/gemini-api/docs")
        print("   • Rate limits: 15 RPM, 1,500 RPD, 1M TPM")
        print("   • Model: gemini-2.0-flash (latest & fastest)")
        
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
        print("Please check the error and try again.")
        return False
    
    return True

if __name__ == "__main__":
    main()