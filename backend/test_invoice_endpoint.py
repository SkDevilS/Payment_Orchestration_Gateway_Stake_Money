#!/usr/bin/env python3
"""
Test the invoice endpoint directly to debug the 400 error
"""

import requests
import json

def get_admin_token():
    """Get admin token for testing"""
    login_url = "http://localhost:5000/api/login"
    
    # You'll need to use actual admin credentials
    login_data = {
        "adminId": "admin",  # Replace with actual admin ID
        "password": "admin123",  # Replace with actual password
        "captcha": "test"  # This might need to be actual captcha
    }
    
    try:
        response = requests.post(login_url, json=login_data)
        if response.status_code == 200:
            data = response.json()
            if data.get('success') and data.get('token'):
                return data['token']
        print(f"Login failed: {response.status_code} - {response.text}")
        return None
    except Exception as e:
        print(f"Login error: {e}")
        return None

def test_invoice_endpoint():
    print("🧪 Testing Invoice Endpoint")
    print("=" * 50)
    
    # Test with a sample transaction ID
    txn_id = "VY_GROS_9000000001_PA232CB695A3C1F19_20260414171709"
    
    # Get admin token
    print("🔐 Getting admin token...")
    token = get_admin_token()
    
    if not token:
        print("❌ Could not get admin token. Testing without auth...")
        headers = {'Content-Type': 'application/json'}
    else:
        print("✅ Got admin token")
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {token}'
        }
    
    url = "http://localhost:5000/api/payin/admin/create-invoice/" + txn_id
    
    print(f"URL: {url}")
    print(f"Transaction ID: {txn_id}")
    print(f"Headers: {headers}")
    print("-" * 50)
    
    try:
        response = requests.post(url, headers=headers)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        try:
            response_data = response.json()
            print(f"Response Data:")
            print(json.dumps(response_data, indent=2))
        except:
            print(f"Response Text: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == '__main__':
    test_invoice_endpoint()