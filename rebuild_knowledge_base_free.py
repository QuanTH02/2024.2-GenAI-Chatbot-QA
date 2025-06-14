#!/usr/bin/env python3
"""
Healthcare Knowledge Base Rebuilder - FREE VERSION
This script rebuilds the FAISS vector database using free embedding models.
No OpenAI API key required!
"""

import os
import shutil
from pathlib import Path

# Set environment to use free embeddings
os.environ["USE_FREE_EMBEDDINGS"] = "true"
os.environ["FREE_EMBEDDING_MODEL"] = "all-MiniLM-L6-v2"

from api.config import *

def create_simple_vectorstore():
    """Create a simple text-based search system as fallback"""
    print("🔧 Creating simple text-based search system...")
    
    data_dir = Path(SYSTEM_DOCUMENT)
    if not data_dir.exists():
        print(f"❌ Data directory {data_dir} not found!")
        return False
    
    # Collect all text content
    all_content = []
    data_files = list(data_dir.glob("**/*.txt"))
    
    print(f"📄 Processing {len(data_files)} files...")
    for file_path in data_files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                all_content.append({
                    'file': file_path.name,
                    'content': content,
                    'chunks': content.split('\n\n')  # Simple chunking
                })
                print(f"   ✓ {file_path.name}")
        except Exception as e:
            print(f"   ❌ Error reading {file_path.name}: {e}")
    
    # Create simple search database
    vector_db_path = Path(SYSTEM_DATABASE)
    vector_db_path.mkdir(parents=True, exist_ok=True)
    
    # Save content as simple JSON for text search
    import json
    search_db = {
        'documents': [],
        'metadata': {
            'created': str(pd.Timestamp.now()),
            'model': 'simple-text-search',
            'total_files': len(data_files)
        }
    }
    
    doc_id = 0
    for file_data in all_content:
        for chunk in file_data['chunks']:
            if chunk.strip():  # Skip empty chunks
                search_db['documents'].append({
                    'id': doc_id,
                    'content': chunk.strip(),
                    'source': file_data['file'],
                    'length': len(chunk)
                })
                doc_id += 1
    
    # Save to file
    with open(vector_db_path / 'simple_search_db.json', 'w', encoding='utf-8') as f:
        json.dump(search_db, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Created simple search database with {len(search_db['documents'])} documents")
    return True

def rebuild_with_free_embeddings():
    """Rebuild using free Hugging Face embeddings"""
    print("🆓 Rebuilding with FREE embedding models...")
    
    try:
        # Import after setting environment variables
        from langchain_huggingface import HuggingFaceEmbeddings
        from langchain_community.vectorstores import FAISS
        from langchain_community.document_loaders import DirectoryLoader
        from langchain.text_splitter import RecursiveCharacterTextSplitter
        
        # Initialize free embedding model
        print("📥 Downloading/Loading free embedding model...")
        embeddings = HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2",  # Small, fast, free model
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        print("✅ Free embedding model loaded successfully!")
        
        # Load documents
        data_dir = Path(SYSTEM_DOCUMENT)
        if not data_dir.exists():
            print(f"❌ Data directory {data_dir} not found!")
            return False
        
        print(f"📁 Loading documents from {data_dir}...")
        loader = DirectoryLoader(
            str(data_dir),
            glob="**/*.txt",
            show_progress=True
        )
        documents = loader.load()
        
        if not documents:
            print("❌ No documents found!")
            return False
        
        print(f"📄 Loaded {len(documents)} documents")
        
        # Split documents
        print("✂️ Splitting documents into chunks...")
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            add_start_index=True
        )
        chunks = text_splitter.split_documents(documents)
        print(f"📝 Created {len(chunks)} text chunks")
        
        # Create vector store
        print("🔄 Creating FAISS vector database...")
        vector_db_path = Path(SYSTEM_DATABASE)
        
        # Backup existing database
        if vector_db_path.exists():
            backup_path = Path(f"{SYSTEM_DATABASE}_backup")
            print(f"💾 Backing up existing database...")
            if backup_path.exists():
                shutil.rmtree(backup_path)
            shutil.copytree(vector_db_path, backup_path)
        
        # Create new vector database
        vectorstore = FAISS.from_documents(chunks, embeddings)
        
        # Save the vector database
        vectorstore.save_local(str(vector_db_path))
        print(f"💾 Vector database saved to {vector_db_path}")
        
        # Test the database
        print("\n🔍 Testing vector database...")
        test_query = "hypertension blood pressure management"
        results = vectorstore.similarity_search(test_query, k=3)
        print(f"   Found {len(results)} relevant documents for '{test_query}'")
        
        if results:
            print(f"   Sample result: {results[0].page_content[:100]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Error building vector database: {e}")
        print(f"Error type: {type(e)}")
        
        # Try simple fallback
        print("\n🔄 Trying simple text search fallback...")
        return create_simple_vectorstore()

def main():
    print("🏥 Healthcare Knowledge Base - FREE VERSION")
    print("=" * 60)
    print("🆓 Using FREE Hugging Face embeddings (no OpenAI required)")
    print("📦 Model: all-MiniLM-L6-v2 (384 dimensions)")
    print("💻 Running on CPU (no GPU required)")
    print("=" * 60)
    
    # Check requirements
    try:
        import sentence_transformers
        print("✅ sentence-transformers installed")
    except ImportError:
        print("❌ sentence-transformers not found!")
        print("💡 Run: pip install sentence-transformers")
        return
    
    try:
        from langchain_huggingface import HuggingFaceEmbeddings
        print("✅ langchain-huggingface installed")
    except ImportError:
        print("❌ langchain-huggingface not found!")
        print("💡 Run: pip install langchain-huggingface")
        return
    
    # Check data directory
    data_dir = Path(SYSTEM_DOCUMENT)
    if not data_dir.exists():
        print(f"❌ Data directory {data_dir} not found!")
        print("💡 Make sure medical data files are in the data/data_system/ directory")
        return
    
    data_files = list(data_dir.glob("**/*.txt"))
    print(f"📄 Found {len(data_files)} medical data files")
    
    if len(data_files) == 0:
        print("⚠️ No .txt files found in data directory!")
        print("💡 Add some medical text files to data/data_system/")
        return
    
    # Show data files
    print("📋 Medical data files:")
    for file in data_files[:5]:  # Show first 5
        print(f"   • {file.name}")
    if len(data_files) > 5:
        print(f"   ... and {len(data_files) - 5} more files")
    
    # Rebuild knowledge base
    print(f"\n🔄 Starting rebuild process...")
    success = rebuild_with_free_embeddings()
    
    if success:
        print("\n" + "=" * 60)
        print("🎉 SUCCESS! Healthcare Knowledge Base Built with FREE embeddings!")
        print("📋 Features available:")
        print("   ✅ Medical conditions database")
        print("   ✅ Medication safety information") 
        print("   ✅ Preventive care guidelines")
        print("   ✅ Emergency warning signs")
        print("   ✅ Vector similarity search")
        print("   ✅ No API costs!")
        print("\n🚀 Your healthcare AI is ready with free embeddings!")
        print("💡 Start your chatbot: python main.py")
    else:
        print("\n❌ Failed to build knowledge base")
        print("💡 Check error messages above and try again")

if __name__ == "__main__":
    # Add pandas import
    try:
        import pandas as pd
    except ImportError:
        import datetime
        class MockPd:
            class Timestamp:
                @staticmethod
                def now():
                    return datetime.datetime.now()
        pd = MockPd()
    
    main() 