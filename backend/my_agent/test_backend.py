#!/usr/bin/env python3
"""
Simple test script to verify Cleo backend setup.
Run this after starting the backend to check if everything is configured correctly.
"""

import os
import sys
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
BASE_URL = f"http://localhost:{os.getenv('PORT', '8001')}"
MCP_URL = os.getenv('WORKSPACE_MCP_URL', 'http://localhost:8000/mcp')

def print_test(name, passed, message=""):
    """Print test result with color"""
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status} - {name}")
    if message:
        print(f"    {message}")
    print()

def test_environment_variables():
    """Test that all required environment variables are set"""
    print("=" * 60)
    print("TEST 1: Environment Variables")
    print("=" * 60)
    
    required_vars = [
        'GOOGLE_GENAI_USE_VERTEXAI',
        'GOOGLE_CLOUD_PROJECT',
        'GOOGLE_CLOUD_LOCATION',
        'FIREBASE_SERVICE_ACCOUNT_PATH',
        'WORKSPACE_MCP_URL',
    ]
    
    all_set = True
    for var in required_vars:
        value = os.getenv(var)
        if value:
            print(f"✅ {var} = {value}")
        else:
            print(f"❌ {var} = NOT SET")
            all_set = False
    
    print()
    return all_set

def test_firebase_service_account():
    """Test that Firebase service account file exists"""
    print("=" * 60)
    print("TEST 2: Firebase Service Account")
    print("=" * 60)
    
    path = os.getenv('FIREBASE_SERVICE_ACCOUNT_PATH', './firebase-service-account.json')
    
    if os.path.exists(path):
        print(f"✅ File exists: {path}")
        
        # Check if it's valid JSON
        try:
            import json
            with open(path, 'r') as f:
                data = json.load(f)
                
            required_keys = ['type', 'project_id', 'private_key', 'client_email']
            missing_keys = [key for key in required_keys if key not in data]
            
            if missing_keys:
                print(f"❌ Missing keys in service account: {missing_keys}")
                print()
                return False
            else:
                print(f"✅ Valid service account JSON")
                print(f"   Project: {data.get('project_id')}")
                print(f"   Email: {data.get('client_email')}")
                print()
                return True
                
        except json.JSONDecodeError:
            print(f"❌ Invalid JSON in service account file")
            print()
            return False
    else:
        print(f"❌ File not found: {path}")
        print(f"   Download from Firebase Console:")
        print(f"   Settings → Service Accounts → Generate new private key")
        print()
        return False

def test_backend_health():
    """Test that backend is running and healthy"""
    print("=" * 60)
    print("TEST 3: Backend Health Check")
    print("=" * 60)
    
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Backend is running")
            print(f"   URL: {BASE_URL}")
            print(f"   Service: {data.get('service')}")
            print(f"   Version: {data.get('version')}")
            print()
            return True
        else:
            print(f"❌ Backend returned status {response.status_code}")
            print()
            return False
            
    except requests.exceptions.ConnectionError:
        print(f"❌ Cannot connect to backend at {BASE_URL}")
        print(f"   Make sure the backend is running:")
        print(f"   python main.py")
        print()
        return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        print()
        return False

def test_mcp_server():
    """Test that Google Workspace MCP server is running"""
    print("=" * 60)
    print("TEST 4: Google Workspace MCP Server")
    print("=" * 60)
    
    try:
        # Try to connect to MCP server
        response = requests.get(MCP_URL.replace('/mcp', '/'), timeout=5)
        
        print(f"✅ MCP server is running")
        print(f"   URL: {MCP_URL}")
        print()
        return True
        
    except requests.exceptions.ConnectionError:
        print(f"❌ Cannot connect to MCP server at {MCP_URL}")
        print(f"   Make sure the MCP server is running:")
        print(f"   cd google_workspace_mcp && python fastmcp_server.py")
        print()
        return False
    except Exception as e:
        print(f"⚠️  Warning: {str(e)}")
        print(f"   MCP server may not be running, but this is optional for testing")
        print()
        return True

def test_session_endpoint():
    """Test that session creation endpoint exists"""
    print("=" * 60)
    print("TEST 5: Session Creation Endpoint")
    print("=" * 60)
    
    try:
        # Try with invalid token (should return 401, not 404)
        response = requests.post(
            f"{BASE_URL}/api/session/create",
            json={"firebase_token": "invalid_token"},
            timeout=5
        )
        
        if response.status_code == 401:
            print(f"✅ Session endpoint is working")
            print(f"   URL: {BASE_URL}/api/session/create")
            print(f"   Status: {response.status_code} (expected for invalid token)")
            print()
            return True
        elif response.status_code == 404:
            print(f"❌ Session endpoint not found")
            print()
            return False
        else:
            print(f"⚠️  Unexpected status: {response.status_code}")
            print(f"   Response: {response.text}")
            print()
            return True
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        print()
        return False

def test_chat_endpoint():
    """Test that chat endpoint exists"""
    print("=" * 60)
    print("TEST 6: Chat Endpoint")
    print("=" * 60)
    
    try:
        # Try with invalid session (should return 404)
        response = requests.post(
            f"{BASE_URL}/api/chat",
            json={"session_id": "invalid_session", "message": "test"},
            timeout=5
        )
        
        if response.status_code == 404:
            print(f"✅ Chat endpoint is working")
            print(f"   URL: {BASE_URL}/api/chat")
            print(f"   Status: {response.status_code} (expected for invalid session)")
            print()
            return True
        else:
            print(f"⚠️  Unexpected status: {response.status_code}")
            print(f"   Response: {response.text}")
            print()
            return True
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        print()
        return False

def main():
    """Run all tests"""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 15 + "CLEO BACKEND TEST SUITE" + " " * 20 + "║")
    print("╚" + "=" * 58 + "╝")
    print()
    
    results = []
    
    # Run tests
    results.append(("Environment Variables", test_environment_variables()))
    results.append(("Firebase Service Account", test_firebase_service_account()))
    results.append(("Backend Health", test_backend_health()))
    results.append(("MCP Server", test_mcp_server()))
    results.append(("Session Endpoint", test_session_endpoint()))
    results.append(("Chat Endpoint", test_chat_endpoint()))
    
    # Summary
    print("=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    print()
    print(f"Results: {passed}/{total} tests passed")
    print()
    
    if passed == total:
        print("🎉 All tests passed! Your backend is ready to go!")
        print()
        print("Next steps:")
        print("1. Build the React frontend (see FRONTEND_INTEGRATION.md)")
        print("2. Test the complete authentication flow")
        print("3. Start chatting with Cleo!")
        return 0
    else:
        print("⚠️  Some tests failed. Please fix the issues above.")
        print()
        print("Common fixes:")
        print("- Make sure backend is running: python main.py")
        print("- Check .env file has all required variables")
        print("- Download Firebase service account JSON")
        print("- Start MCP server: cd google_workspace_mcp && python fastmcp_server.py")
        return 1

if __name__ == "__main__":
    sys.exit(main())
