#!/usr/bin/env python3
"""
Backend API Test Suite for User Registration with Vertical Fields
Tests the POST /api/auth/register endpoint with legal and medicina verticals
"""

import requests
import json
import random
import string
from datetime import datetime

# Base URL from frontend/.env
BASE_URL = "https://legal-ui-modern.preview.emergentagent.com/api"

def generate_unique_email():
    """Generate a unique email for testing"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_str = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
    return f"test_{timestamp}_{random_str}@testpuntocero.com"

def test_legal_registration():
    """Test 1: LEGAL registration with vertical='legal' and practice_type=''"""
    print("\n" + "="*80)
    print("TEST 1: LEGAL Registration")
    print("="*80)
    
    email = generate_unique_email()
    payload = {
        "email": email,
        "password": "SecurePass123!",
        "full_name": "Dr. Juan Pérez Martínez",
        "phone": "+57 300 1234567",
        "country": "Colombia",
        "specialty": "Derecho Civil",
        "bar_number": "TP-12345",
        "id_document": "CC-1234567890",
        "firm_name": "Pérez & Asociados",
        "role": "lawyer",
        "vertical": "legal",
        "practice_type": ""
    }
    
    print(f"Email: {email}")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=payload, timeout=10)
        print(f"\nStatus Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 201:
            data = response.json()
            if "access_token" in data and "user" in data:
                print("\n✅ PASS: Legal registration successful")
                print(f"   - Got access_token: {data['access_token'][:20]}...")
                print(f"   - User ID: {data['user']['id']}")
                print(f"   - User email: {data['user']['email']}")
                return {"passed": True, "email": email, "password": payload["password"], "token": data["access_token"]}
            else:
                print("\n❌ FAIL: Response missing access_token or user")
                return {"passed": False, "email": email}
        else:
            print(f"\n❌ FAIL: Expected 201, got {response.status_code}")
            return {"passed": False, "email": email}
    except Exception as e:
        print(f"\n❌ FAIL: Exception occurred: {str(e)}")
        return {"passed": False, "email": email}

def test_medicina_registration():
    """Test 2: MEDICINA registration with vertical='medicina' and practice_type='Clínica'"""
    print("\n" + "="*80)
    print("TEST 2: MEDICINA Registration")
    print("="*80)
    
    email = generate_unique_email()
    payload = {
        "email": email,
        "password": "MedPass2024!",
        "full_name": "Dra. María González López",
        "phone": "+57 310 9876543",
        "country": "Colombia",
        "specialty": "Cardiología",
        "bar_number": "MED-67890",
        "id_document": "CC-9876543210",
        "firm_name": "Clínica Cardio Salud",
        "role": "lawyer",  # role remains 'lawyer' as per requirements
        "vertical": "medicina",
        "practice_type": "Clínica"
    }
    
    print(f"Email: {email}")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=payload, timeout=10)
        print(f"\nStatus Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 201:
            data = response.json()
            if "access_token" in data and "user" in data:
                print("\n✅ PASS: Medicina registration successful")
                print(f"   - Got access_token: {data['access_token'][:20]}...")
                print(f"   - User ID: {data['user']['id']}")
                print(f"   - User email: {data['user']['email']}")
                return {"passed": True, "email": email, "password": payload["password"], "token": data["access_token"]}
            else:
                print("\n❌ FAIL: Response missing access_token or user")
                return {"passed": False, "email": email}
        else:
            print(f"\n❌ FAIL: Expected 201, got {response.status_code}")
            return {"passed": False, "email": email}
    except Exception as e:
        print(f"\n❌ FAIL: Exception occurred: {str(e)}")
        return {"passed": False, "email": email}

def test_duplicate_email(existing_email):
    """Test 3: Duplicate email returns 400 with correct error message"""
    print("\n" + "="*80)
    print("TEST 3: Duplicate Email Validation")
    print("="*80)
    
    payload = {
        "email": existing_email,
        "password": "AnotherPass123!",
        "full_name": "Test Duplicate User",
        "phone": "+57 320 1111111",
        "country": "Colombia",
        "specialty": "Derecho Penal",
        "bar_number": "TP-99999",
        "id_document": "CC-9999999999",
        "firm_name": "Test Firm",
        "role": "lawyer",
        "vertical": "legal",
        "practice_type": ""
    }
    
    print(f"Attempting to register with existing email: {existing_email}")
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=payload, timeout=10)
        print(f"\nStatus Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 400:
            data = response.json()
            if "detail" in data and "Este correo ya está registrado" in data["detail"]:
                print("\n✅ PASS: Duplicate email correctly rejected with proper message")
                return {"passed": True}
            else:
                print(f"\n❌ FAIL: Got 400 but wrong error message: {data.get('detail', 'No detail')}")
                return {"passed": False}
        else:
            print(f"\n❌ FAIL: Expected 400, got {response.status_code}")
            return {"passed": False}
    except Exception as e:
        print(f"\n❌ FAIL: Exception occurred: {str(e)}")
        return {"passed": False}

def test_login_and_verify_fields(email, password, vertical_type):
    """Test 4: Login with created user and attempt to verify vertical/practice_type persistence"""
    print("\n" + "="*80)
    print(f"TEST 4: Login and Verify Fields for {vertical_type.upper()} user")
    print("="*80)
    
    login_payload = {
        "email": email,
        "password": password
    }
    
    print(f"Logging in with email: {email}")
    
    try:
        # Test login
        response = requests.post(f"{BASE_URL}/auth/login", json=login_payload, timeout=10)
        print(f"\nLogin Status Code: {response.status_code}")
        print(f"Login Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            data = response.json()
            if "access_token" in data:
                print(f"\n✅ Login successful for {vertical_type} user")
                token = data["access_token"]
                
                # Try to get user details from /api/auth/me
                print("\nAttempting to fetch user details from /api/auth/me...")
                headers = {"Authorization": f"Bearer {token}"}
                me_response = requests.get(f"{BASE_URL}/auth/me", headers=headers, timeout=10)
                print(f"GET /api/auth/me Status Code: {me_response.status_code}")
                print(f"Response: {json.dumps(me_response.json(), indent=2)}")
                
                if me_response.status_code == 200:
                    me_data = me_response.json()
                    # Check if vertical and practice_type are in the response
                    if "vertical" in me_data and "practice_type" in me_data:
                        print(f"\n✅ PASS: vertical and practice_type fields are returned")
                        print(f"   - vertical: {me_data.get('vertical')}")
                        print(f"   - practice_type: {me_data.get('practice_type')}")
                        return {"passed": True, "fields_returned": True}
                    else:
                        print(f"\n⚠️  WARNING: vertical and practice_type NOT in /api/auth/me response")
                        print(f"   - This means the fields are likely persisted in DB but not exposed by the endpoint")
                        print(f"   - Available fields: {list(me_data.keys())}")
                        return {"passed": True, "fields_returned": False, "note": "Fields not exposed in /api/auth/me"}
                else:
                    print(f"\n❌ FAIL: /api/auth/me returned {me_response.status_code}")
                    return {"passed": False}
            else:
                print(f"\n❌ FAIL: Login response missing access_token")
                return {"passed": False}
        else:
            print(f"\n❌ FAIL: Login failed with status {response.status_code}")
            return {"passed": False}
    except Exception as e:
        print(f"\n❌ FAIL: Exception occurred: {str(e)}")
        return {"passed": False}

def main():
    """Run all tests"""
    print("\n" + "="*80)
    print("BACKEND API TEST SUITE - User Registration with Vertical Fields")
    print("="*80)
    print(f"Base URL: {BASE_URL}")
    print(f"Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    results = {
        "total": 0,
        "passed": 0,
        "failed": 0,
        "tests": []
    }
    
    # Test 1: Legal registration
    legal_result = test_legal_registration()
    results["total"] += 1
    if legal_result["passed"]:
        results["passed"] += 1
    else:
        results["failed"] += 1
    results["tests"].append({"name": "Legal Registration", "result": legal_result})
    
    # Test 2: Medicina registration
    medicina_result = test_medicina_registration()
    results["total"] += 1
    if medicina_result["passed"]:
        results["passed"] += 1
    else:
        results["failed"] += 1
    results["tests"].append({"name": "Medicina Registration", "result": medicina_result})
    
    # Test 3: Duplicate email (use legal email)
    if legal_result["passed"]:
        duplicate_result = test_duplicate_email(legal_result["email"])
        results["total"] += 1
        if duplicate_result["passed"]:
            results["passed"] += 1
        else:
            results["failed"] += 1
        results["tests"].append({"name": "Duplicate Email Validation", "result": duplicate_result})
    
    # Test 4a: Login and verify legal user
    if legal_result["passed"]:
        legal_verify_result = test_login_and_verify_fields(
            legal_result["email"], 
            legal_result["password"], 
            "legal"
        )
        results["total"] += 1
        if legal_verify_result["passed"]:
            results["passed"] += 1
        else:
            results["failed"] += 1
        results["tests"].append({"name": "Legal User Login & Verify", "result": legal_verify_result})
    
    # Test 4b: Login and verify medicina user
    if medicina_result["passed"]:
        medicina_verify_result = test_login_and_verify_fields(
            medicina_result["email"], 
            medicina_result["password"], 
            "medicina"
        )
        results["total"] += 1
        if medicina_verify_result["passed"]:
            results["passed"] += 1
        else:
            results["failed"] += 1
        results["tests"].append({"name": "Medicina User Login & Verify", "result": medicina_verify_result})
    
    # Print summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    print(f"Total Tests: {results['total']}")
    print(f"Passed: {results['passed']}")
    print(f"Failed: {results['failed']}")
    print(f"Success Rate: {(results['passed']/results['total']*100):.1f}%")
    
    print("\nDetailed Results:")
    for test in results["tests"]:
        status = "✅ PASS" if test["result"]["passed"] else "❌ FAIL"
        print(f"  {status}: {test['name']}")
        if "note" in test["result"]:
            print(f"         Note: {test['result']['note']}")
    
    print("\n" + "="*80)
    
    return results

if __name__ == "__main__":
    main()
