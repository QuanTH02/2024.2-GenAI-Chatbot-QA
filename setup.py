#!/usr/bin/env python3
"""
Healthcare Chatbot Setup Script
This script helps set up the healthcare consultant chatbot application.
"""

import os
import subprocess
import sys
from pathlib import Path

def create_directories():
    """Create necessary directories"""
    dirs = [
        "vectorstores",
        "data/data_system", 
        "data/data_user"
    ]
    
    for dir_path in dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"✓ Created directory: {dir_path}")

def install_requirements():
    """Install Python requirements"""
    print("Installing Python requirements...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Python requirements installed successfully")
    except subprocess.CalledProcessError:
        print("✗ Failed to install requirements")
        return False
    return True

def check_env_file():
    """Check if .env file exists"""
    if not os.path.exists(".env"):
        print("⚠ No .env file found!")
        print("Please rename 'env_template.txt' to '.env' and fill in your OpenAI API key")
        return False
    else:
        print("✓ .env file found")
        return True

def setup_sample_healthcare_data():
    """Create sample healthcare documents"""
    sample_data_dir = Path("data/data_system")
    sample_file = sample_data_dir / "healthcare_basics.txt"
    
    if not sample_file.exists():
        sample_content = """
# Healthcare Basics

## Common Health Tips
1. Maintain a balanced diet with plenty of fruits and vegetables
2. Exercise regularly - at least 30 minutes a day
3. Get adequate sleep (7-9 hours for adults)
4. Stay hydrated by drinking plenty of water
5. Practice good hygiene, especially hand washing
6. Schedule regular check-ups with your healthcare provider

## Warning Signs to See a Doctor
- Persistent fever over 101°F (38.3°C)
- Severe chest pain or difficulty breathing
- Sudden severe headache
- Signs of stroke: face drooping, arm weakness, speech difficulty
- Severe abdominal pain
- Any symptoms that concern you

## Mental Health
- Mental health is as important as physical health
- Seek help if you experience persistent sadness, anxiety, or mood changes
- Practice stress management techniques like meditation or deep breathing
- Maintain social connections and relationships

## First Aid Basics
- For cuts: Clean, apply pressure, and bandage
- For burns: Cool with running water, don't use ice
- For sprains: Rest, ice, compression, elevation (RICE)
- Call emergency services (911) for serious injuries

Remember: This information is for educational purposes only and does not replace professional medical advice.
"""
        
        with open(sample_file, 'w', encoding='utf-8') as f:
            f.write(sample_content)
        print(f"✓ Created sample healthcare data: {sample_file}")
    else:
        print("✓ Sample healthcare data already exists")

def main():
    print("🏥 Healthcare Chatbot Setup")
    print("=" * 50)
    
    # Create directories
    create_directories()
    
    # Setup sample data
    setup_sample_healthcare_data()
    
    # Install requirements
    if not install_requirements():
        return
    
    # Check environment file
    env_exists = check_env_file()
    
    print("\n" + "=" * 50)
    print("Setup Summary:")
    print("✓ Directories created")
    print("✓ Sample healthcare data created")
    print("✓ Python requirements installed")
    
    if env_exists:
        print("✓ Environment file found")
    else:
        print("⚠ Environment file needs setup")
    
    print("\nNext Steps:")
    if not env_exists:
        print("1. Rename 'env_template.txt' to '.env'")
        print("2. Edit .env file and add your OpenAI API key")
        print("3. Set up PostgreSQL database (see database_init.sql)")
    else:
        print("1. Set up PostgreSQL database (see database_init.sql)")
    
    print("4. Start the backend: python main.py")
    print("5. Start the frontend: streamlit run ui.py")
    
    print("\nFor healthcare demo, add medical documents to data/data_system/")
    print("Users can upload their own documents through the web interface.")

if __name__ == "__main__":
    main() 