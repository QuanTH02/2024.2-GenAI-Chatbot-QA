#!/usr/bin/env python3
"""
Test script để kiểm tra file upload và processing
"""

import requests
import json
import time

def test_file_processing():
    """Test file processing endpoint"""
    try:
        print("🔍 Testing file processing for user_id=1...")
        response = requests.get('http://127.0.0.1:8000/test_file_processing/1')
        
        if response.status_code == 200:
            data = response.json()
            print("✅ File processing test successful!")
            print(f"📁 Files found: {data.get('files_found', 0)}")
            
            for result in data.get('processing_results', []):
                print(f"\n📄 File: {result.get('filename', 'Unknown')}")
                print(f"   Status: {result.get('processing_status', 'Unknown')}")
                print(f"   Content length: {result.get('content_length', 0)} characters")
                
                if 'content_preview' in result:
                    preview = result['content_preview'][:200]
                    print(f"   Preview: {preview}...")
                
                if 'error' in result:
                    print(f"   ❌ Error: {result['error']}")
            
            return True
        else:
            print(f"❌ File processing test failed: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing file processing: {e}")
        return False

def test_debug_cache():
    """Test debug cache endpoint"""
    try:
        print("\n🔍 Testing debug cache for user_id=1...")
        response = requests.get('http://127.0.0.1:8000/debug_cache/1')
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Debug cache test successful!")
            print(f"📊 Documents in cache: {data.get('docs_count', 0)}")
            print(f"🔑 Cache keys: {data.get('cache_keys', [])}")
            
            sample_docs = data.get('sample_docs', [])
            if sample_docs:
                print(f"\n📝 Sample documents:")
                for i, doc in enumerate(sample_docs[:2]):
                    print(f"   Doc {i+1}: {doc.get('source', 'Unknown')} - {len(doc.get('content', ''))} chars")
            
            return True
        else:
            print(f"❌ Debug cache test failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing debug cache: {e}")
        return False

def test_user_data_chat():
    """Test chat with user data"""
    try:
        print("\n🔍 Testing chat with user data...")
        
        data = {
            "question": "Can you summarize the file I have uploaded?",
            "conversation_id": 1,
            "user_id": 1
        }
        
        response = requests.post(
            'http://127.0.0.1:8000/get_answer_about_users_data/',
            json=data,
            stream=True
        )
        
        if response.status_code == 200:
            print("✅ Chat test started successfully!")
            print("📝 Response:")
            
            full_response = ""
            for chunk in response.iter_content(chunk_size=1024, decode_unicode=True):
                if chunk:
                    full_response += chunk
                    print(chunk, end='', flush=True)
            
            print(f"\n\n📊 Total response length: {len(full_response)} characters")
            
            # Check if response mentions uploaded files
            if "upload" in full_response.lower() or "file" in full_response.lower():
                print("✅ Response mentions uploaded files - Good!")
            else:
                print("⚠️ Response doesn't mention uploaded files - May need investigation")
            
            return True
        else:
            print(f"❌ Chat test failed: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing chat: {e}")
        return False

def main():
    print("🚀 Starting file upload functionality tests...\n")
    
    # Wait for server to be ready
    print("⏳ Waiting for server to be ready...")
    time.sleep(3)
    
    # Test 1: File processing
    test1_passed = test_file_processing()
    
    # Test 2: Debug cache
    test2_passed = test_debug_cache()
    
    # Test 3: Chat with user data
    test3_passed = test_user_data_chat()
    
    # Summary
    print("\n" + "="*50)
    print("📋 TEST SUMMARY:")
    print(f"   File Processing: {'✅ PASS' if test1_passed else '❌ FAIL'}")
    print(f"   Debug Cache: {'✅ PASS' if test2_passed else '❌ FAIL'}")
    print(f"   User Data Chat: {'✅ PASS' if test3_passed else '❌ FAIL'}")
    
    if all([test1_passed, test2_passed, test3_passed]):
        print("\n🎉 All tests passed! File upload functionality is working correctly.")
    else:
        print("\n⚠️ Some tests failed. Please check the server logs for more details.")

if __name__ == "__main__":
    main() 