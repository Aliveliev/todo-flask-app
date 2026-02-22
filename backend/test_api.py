#!/usr/bin/env python3
"""
Simple API test script for manual testing
"""
import requests
import json

BASE_URL = 'http://localhost:5000/api'

def print_response(response):
    """Print response in a nice format"""
    print(f"Status: {response.status_code}")
    try:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except:
        print(f"Response: {response.text}")
    print("-" * 50)

def test_api():
    """Test API endpoints"""
    
    print("🚀 Testing Todo API\n")
    
    # Test 1: Register
    print("1️⃣ Testing Registration...")
    response = requests.post(f'{BASE_URL}/auth/register', json={
        'email': 'test@example.com',
        'password': 'password123'
    })
    print_response(response)
    
    if response.status_code == 201:
        tokens = response.json()
        access_token = tokens['access_token']
        headers = {'Authorization': f'Bearer {access_token}'}
        
        # Test 2: Get user info
        print("2️⃣ Testing Get User Info...")
        response = requests.get(f'{BASE_URL}/auth/me', headers=headers)
        print_response(response)
        
        # Test 3: Create todo
        print("3️⃣ Testing Create Todo...")
        response = requests.post(f'{BASE_URL}/todos', 
            headers=headers,
            json={
                'title': 'Test Todo from Script',
                'description': 'This is a test'
            }
        )
        print_response(response)
        
        if response.status_code == 201:
            todo = response.json()
            todo_id = todo['id']
            
            # Test 4: Get all todos
            print("4️⃣ Testing Get All Todos...")
            response = requests.get(f'{BASE_URL}/todos', headers=headers)
            print_response(response)
            
            # Test 5: Update todo
            print("5️⃣ Testing Update Todo...")
            response = requests.put(f'{BASE_URL}/todos/{todo_id}',
                headers=headers,
                json={
                    'title': 'Updated Todo',
                    'completed': True
                }
            )
            print_response(response)
            
            # Test 6: Delete todo
            print("6️⃣ Testing Delete Todo...")
            response = requests.delete(f'{BASE_URL}/todos/{todo_id}', headers=headers)
            print(f"Status: {response.status_code}")
            print("-" * 50)
            
            # Test 7: Login
            print("7️⃣ Testing Login...")
            response = requests.post(f'{BASE_URL}/auth/login', json={
                'email': 'test@example.com',
                'password': 'password123'
            })
            print_response(response)
    
    print("✅ API tests completed!")

if __name__ == '__main__':
    try:
        test_api()
    except requests.exceptions.ConnectionError:
        print("❌ Error: Cannot connect to API. Make sure the server is running on http://localhost:5000")
    except Exception as e:
        print(f"❌ Error: {e}")
