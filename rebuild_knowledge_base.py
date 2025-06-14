#!/usr/bin/env python3
"""
Healthcare Knowledge Base Rebuilder
This script rebuilds the FAISS vector database with updated medical information.
"""

import os
import shutil
from pathlib import Path
from api.services.vectorstore_faiss import VectorStore
from api.config import *

def rebuild_system_knowledge_base():
    """Rebuild the system knowledge base with medical data"""
    print("🏥 Rebuilding Healthcare Knowledge Base...")
    
    # Check if data directory exists
    data_dir = Path(SYSTEM_DOCUMENT)
    if not data_dir.exists():
        print(f"❌ Data directory {data_dir} not found!")
        return False
    
    # List available data files
    print(f"📁 Scanning data directory: {data_dir}")
    data_files = list(data_dir.glob("*.txt"))
    
    if not data_files:
        print("⚠️ No .txt files found in data directory!")
        return False
    
    print(f"📄 Found {len(data_files)} data files:")
    for file in data_files:
        print(f"   - {file.name}")
    
    # Backup existing vector database
    vector_db_path = Path(SYSTEM_DATABASE)
    if vector_db_path.exists():
        backup_path = Path(f"{SYSTEM_DATABASE}_backup")
        print(f"💾 Backing up existing database to {backup_path}")
        if backup_path.exists():
            shutil.rmtree(backup_path)
        shutil.copytree(vector_db_path, backup_path)
    
    try:
        # Create new VectorStore instance (this will rebuild the database)
        print("🔄 Building new vector database...")
        vectorstore = VectorStore("system")
        
        # Test the new database
        if vectorstore.system_retriever:
            print("✅ Healthcare knowledge base rebuilt successfully!")
            
            # Test search functionality
            print("\n🔍 Testing search functionality...")
            test_query = "hypertension management"
            results = vectorstore.system_retriever.invoke(test_query)
            print(f"   Found {len(results)} relevant documents for '{test_query}'")
            
            if results:
                print(f"   Sample result: {results[0].page_content[:100]}...")
            
            return True
        else:
            print("❌ Failed to create vector database!")
            return False
            
    except Exception as e:
        print(f"❌ Error rebuilding knowledge base: {e}")
        
        # Restore backup if available
        backup_path = Path(f"{SYSTEM_DATABASE}_backup")
        if backup_path.exists():
            print("🔄 Restoring backup database...")
            if vector_db_path.exists():
                shutil.rmtree(vector_db_path)
            shutil.copytree(backup_path, vector_db_path)
            print("✅ Backup restored")
        
        return False

def add_medical_specialties():
    """Add specialized medical content"""
    specialties_dir = Path(SYSTEM_DOCUMENT) / "specialties"
    specialties_dir.mkdir(exist_ok=True)
    
    # Add cardiology information
    cardiology_content = """
# Cardiology - Heart and Cardiovascular Health

## Common Cardiovascular Conditions

### Coronary Artery Disease (CAD)
**Definition**: Narrowing of coronary arteries due to plaque buildup
**Risk Factors**: High cholesterol, hypertension, smoking, diabetes, family history
**Symptoms**: Chest pain (angina), shortness of breath, fatigue
**Management**: Lifestyle changes, medications, possible procedures (angioplasty, bypass)

### Heart Failure
**Definition**: Heart's inability to pump blood effectively
**Types**: Systolic (reduced ejection fraction) vs. Diastolic (preserved ejection fraction)
**Symptoms**: Shortness of breath, fatigue, swelling in legs/feet
**Management**: ACE inhibitors, diuretics, lifestyle modifications

### Atrial Fibrillation
**Definition**: Irregular heart rhythm affecting the atria
**Symptoms**: Palpitations, fatigue, shortness of breath, dizziness
**Complications**: Increased stroke risk
**Management**: Rate/rhythm control, anticoagulation therapy

## Cardiovascular Risk Assessment
### Framingham Risk Score
- Estimates 10-year cardiovascular disease risk
- Factors: Age, sex, cholesterol levels, blood pressure, smoking, diabetes

### ASCVD Risk Calculator
- American Heart Association tool
- Guides statin therapy decisions
- Includes race/ethnicity factors

## Heart-Healthy Lifestyle
### Diet Recommendations
- DASH diet or Mediterranean diet
- Limit sodium to <2300mg/day
- Increase fruits, vegetables, whole grains
- Choose lean proteins and healthy fats

### Exercise Guidelines
- 150 minutes moderate-intensity aerobic activity weekly
- 2+ days of muscle-strengthening activities
- Start slowly and progress gradually

### Risk Factor Management
- Blood pressure <130/80 mmHg
- LDL cholesterol <100 mg/dL (lower for high-risk patients)
- HbA1c <7% for diabetes
- Smoking cessation

**Emergency Signs**: Call 911 for chest pain, severe shortness of breath, sudden weakness, or signs of stroke.
"""
    
    with open(specialties_dir / "cardiology.txt", "w", encoding="utf-8") as f:
        f.write(cardiology_content)
    
    print("✅ Added Cardiology specialty content")

def main():
    print("🏥 Healthcare Knowledge Base Management")
    print("=" * 50)
    
    # Add specialized medical content
    add_medical_specialties()
    
    # Rebuild the knowledge base
    success = rebuild_system_knowledge_base()
    
    if success:
        print("\n" + "=" * 50)
        print("✅ Healthcare Knowledge Base Ready!")
        print("📋 Available topics:")
        print("   • Common medical conditions")
        print("   • Medication safety and interactions")
        print("   • Preventive care guidelines")
        print("   • Emergency warning signs")
        print("   • Cardiology specialties")
        print("\n🚀 Your healthcare AI is now enhanced with medical knowledge!")
    else:
        print("\n❌ Failed to rebuild knowledge base")
        print("💡 Check data files and try again")

if __name__ == "__main__":
    main() 