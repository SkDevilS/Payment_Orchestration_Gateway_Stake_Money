#!/usr/bin/env python3
"""
Comprehensive Invoice Endpoint Testing Script
Tests multiple aspects of the invoice creation endpoint
"""
import requests
import json
import sys
from datetime import datetime

# Configuration
API_BASE_URL = "https://api.moneystake.in/api"
ADMIN_ID = "admin"
ADMIN_PASSWORD = "Admin@123"

# Test transaction IDs (add more as needed)
TEST_TRANSACTIONS = [
    "VV_GROS_900000001_PA79B2619AB4C0CD5_20260414173319",
    # Add more transaction IDs here if needed
]

class Colors:
    """ANSI color codes for terminal output"""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    BOLD = '\033[1m'
    END = '\033[0m'

def print_header(text):
    """Print a formatted header"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'=' * 80}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text.center(80)}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'=' * 80}{Colors.END}\n")

def print_success(text):
    """Print success message"""
    print(f"{Colors.GREEN}✓ {text}{Colors.END}")

def print_error(text):
    """Print error message"""
    print(f"{Colors.RED}✗ {text}{Colors.END}")

def print_warning(text):
    """Print warning message"""
    print(f"{Colors.YELLOW}⚠ {text}{Colors.END}")

def print_info(text):
    """Print info message"""
    print(f"{Colors.BLUE}ℹ {text}{Colors.END}")

def test_api_health():
    """Test if the API is reachable"""
    print_header("TEST 1: API Health Check")
    
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        print_info(f"Health endpoint status: {response.status_code}")
        
        if response.status_code == 200:
            print_success("API is reachable")
            return True
        else:
            print_warning(f"Health check returned {response.status_code}")
            return True  # API is reachable but health endpoint might not exist
    except requests.exceptions.RequestException as e:
        print_error(f"API is not reachable: {e}")
        return False

def test_admin_login():
    """Test admin login and get token"""
    print_header("TEST 2: Admin Login")
    
    try:
        print_info(f"Attempting login with admin ID: {ADMIN_ID}")
        
        response = requests.post(
            f"{API_BASE_URL}/admin/login",
            json={
                "adminId": ADMIN_ID,
                "password": ADMIN_PASSWORD
            },
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        print_info(f"Login response status: {response.status_code}")
        print_info(f"Response headers: {dict(response.headers)}")
        
        if response.status_code != 200:
            print_error(f"Login failed with status {response.status_code}")
            print_error(f"Response: {response.text[:500]}")
            return None
        
        try:
            data = response.json()
        except json.JSONDecodeError:
            print_error("Failed to parse login response as JSON")
            print_error(f"Response text: {response.text[:500]}")
            return None
        
        if not data.get('success'):
            print_error(f"Login failed: {data.get('message', 'Unknown error')}")
            return None
        
        token = data.get('token')
        if not token:
            print_error("No token in response")
            return None
        
        print_success("Login successful")
        print_info(f"Token: {token[:30]}...")
        return token
        
    except requests.exceptions.RequestException as e:
        print_error(f"Login request failed: {e}")
        return None

def test_transaction_exists(token, txn_id):
    """Check if transaction exists in database"""
    print_header(f"TEST 3: Check Transaction Exists - {txn_id}")
    
    try:
        # Try to get transaction details from payin report endpoint
        response = requests.get(
            f"{API_BASE_URL}/payin/transactions",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            },
            params={"txn_id": txn_id},
            timeout=10
        )
        
        print_info(f"Transaction check status: {response.status_code}")
        
        if response.status_code == 200:
            try:
                data = response.json()
                if data.get('success') and data.get('transactions'):
                    print_success(f"Transaction {txn_id} exists")
                    return True
            except:
                pass
        
        print_warning(f"Could not verify transaction existence (this is OK)")
        return True  # Continue anyway
        
    except Exception as e:
        print_warning(f"Transaction check failed: {e}")
        return True  # Continue anyway

def test_invoice_endpoint_direct(token, txn_id):
    """Test invoice creation endpoint directly"""
    print_header(f"TEST 4: Create Invoice - {txn_id}")
    
    try:
        url = f"{API_BASE_URL}/payin/admin/create-invoice/{txn_id}"
        print_info(f"Endpoint URL: {url}")
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}"
        }
        print_info(f"Request headers: {json.dumps(headers, indent=2)}")
        
        print_info("Sending POST request...")
        response = requests.post(
            url,
            json={},  # Send empty JSON body to satisfy Flask
            headers=headers,
            timeout=30
        )
        
        print_info(f"Response status: {response.status_code}")
        print_info(f"Response headers: {dict(response.headers)}")
        print_info(f"Response content-type: {response.headers.get('content-type', 'N/A')}")
        
        # Check if response is HTML (error page)
        content_type = response.headers.get('content-type', '')
        if 'text/html' in content_type:
            print_error("Received HTML response instead of JSON!")
            print_error("This indicates the request didn't reach the Flask endpoint")
            print_error(f"Response body (first 500 chars):\n{response.text[:500]}")
            return False
        
        # Try to parse JSON response
        try:
            data = response.json()
            print_info(f"Response JSON:\n{json.dumps(data, indent=2)}")
            
            if response.status_code == 200 and data.get('success'):
                print_success("Invoice created successfully!")
                return True
            else:
                print_error(f"Invoice creation failed: {data.get('message', 'Unknown error')}")
                return False
                
        except json.JSONDecodeError:
            print_error("Failed to parse response as JSON")
            print_error(f"Response text: {response.text[:500]}")
            return False
            
    except requests.exceptions.Timeout:
        print_error("Request timed out after 30 seconds")
        return False
    except requests.exceptions.RequestException as e:
        print_error(f"Request failed: {e}")
        return False

def test_invoice_with_body(token, txn_id):
    """Test invoice creation with request body (in case endpoint expects it)"""
    print_header(f"TEST 5: Create Invoice with Body - {txn_id}")
    
    try:
        url = f"{API_BASE_URL}/payin/admin/create-invoice/{txn_id}"
        
        # Try sending with empty JSON body
        response = requests.post(
            url,
            json={},
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {token}"
            },
            timeout=30
        )
        
        print_info(f"Response status: {response.status_code}")
        
        content_type = response.headers.get('content-type', '')
        if 'text/html' in content_type:
            print_warning("Still receiving HTML response with body")
            return False
        
        try:
            data = response.json()
            if response.status_code == 200 and data.get('success'):
                print_success("Invoice created successfully with body!")
                return True
            else:
                print_info(f"Response: {data.get('message', 'Unknown error')}")
                return False
        except:
            print_warning("Could not parse response")
            return False
            
    except Exception as e:
        print_error(f"Request failed: {e}")
        return False

def test_endpoint_exists(token):
    """Test if the endpoint exists by trying different HTTP methods"""
    print_header("TEST 6: Endpoint Existence Check")
    
    url = f"{API_BASE_URL}/payin/admin/create-invoice/test"
    
    # Try GET (should fail but tell us if endpoint exists)
    try:
        response = requests.get(
            url,
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        print_info(f"GET request status: {response.status_code}")
        
        if response.status_code == 405:
            print_success("Endpoint exists (Method Not Allowed for GET)")
            return True
        elif response.status_code == 404:
            print_error("Endpoint not found (404)")
            return False
        else:
            print_info(f"Unexpected status: {response.status_code}")
            
    except Exception as e:
        print_error(f"Request failed: {e}")
    
    return None

def main():
    """Run all tests"""
    print(f"\n{Colors.BOLD}Invoice Endpoint Comprehensive Test Suite{Colors.END}")
    print(f"{Colors.BOLD}Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Colors.END}")
    
    results = {
        'total': 0,
        'passed': 0,
        'failed': 0
    }
    
    # Test 1: API Health
    if not test_api_health():
        print_error("\nAPI is not reachable. Stopping tests.")
        sys.exit(1)
    
    # Test 2: Admin Login
    token = test_admin_login()
    if not token:
        print_error("\nFailed to get admin token. Stopping tests.")
        sys.exit(1)
    
    # Test 6: Check if endpoint exists
    test_endpoint_exists(token)
    
    # Test with each transaction
    for txn_id in TEST_TRANSACTIONS:
        # Test 3: Check transaction exists
        test_transaction_exists(token, txn_id)
        
        # Test 4: Direct invoice creation
        results['total'] += 1
        if test_invoice_endpoint_direct(token, txn_id):
            results['passed'] += 1
        else:
            results['failed'] += 1
            
            # Test 5: Try with body
            results['total'] += 1
            if test_invoice_with_body(token, txn_id):
                results['passed'] += 1
            else:
                results['failed'] += 1
    
    # Print summary
    print_header("TEST SUMMARY")
    print(f"Total tests: {results['total']}")
    print_success(f"Passed: {results['passed']}")
    print_error(f"Failed: {results['failed']}")
    
    print(f"\n{Colors.BOLD}Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Colors.END}\n")
    
    # Exit with appropriate code
    sys.exit(0 if results['failed'] == 0 else 1)

if __name__ == "__main__":
    main()
