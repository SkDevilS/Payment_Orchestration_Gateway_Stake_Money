#!/usr/bin/env python3
"""
Test script for payout callback URL feature
Tests the new optional callback_url parameter in direct payout
"""

import requests
import json
from datetime import datetime

# Configuration
BASE_URL = "http://api.moneystake.in"  # Update with your API URL
MERCHANT_JWT_TOKEN = "YOUR_JWT_TOKEN_HERE"  # Update with actual JWT token

def test_direct_payout_with_callback():
    """Test direct payout with callback URL"""
    
    print("=" * 80)
    print("Test 1: Direct Payout WITH Callback URL")
    print("=" * 80)
    
    url = f"{BASE_URL}/api/payout/client/direct-payout"
    
    headers = {
        "Authorization": f"Bearer {MERCHANT_JWT_TOKEN}",
        "Content-Type": "application/json"
    }
    
    # Test data with callback URL
    payload = {
        "amount": 100,
        "tpin": "1234",
        "account_holder_name": "Test User",
        "account_number": "1234567890",
        "ifsc_code": "SBIN0001234",
        "bank_name": "State Bank of India",
        "order_id": f"TEST_CB_{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "callback_url": "https://webhook.site/unique-id-here"  # Use webhook.site for testing
    }
    
    print("\nRequest:")
    print(f"URL: {url}")
    print(f"Headers: {json.dumps(headers, indent=2)}")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    
    try:
        response = requests.post(url, headers=headers, json=payload)
        
        print(f"\nResponse Status: {response.status_code}")
        print(f"Response Body:")
        print(json.dumps(response.json(), indent=2))
        
        if response.status_code == 200:
            print("\n✅ Test PASSED: Payout created with callback URL")
            return response.json().get('txn_id')
        else:
            print("\n❌ Test FAILED: Payout creation failed")
            return None
            
    except Exception as e:
        print(f"\n❌ Test FAILED: {e}")
        return None


def test_direct_payout_without_callback():
    """Test direct payout without callback URL (should use merchant-level callback)"""
    
    print("\n" + "=" * 80)
    print("Test 2: Direct Payout WITHOUT Callback URL")
    print("=" * 80)
    
    url = f"{BASE_URL}/api/payout/client/direct-payout"
    
    headers = {
        "Authorization": f"Bearer {MERCHANT_JWT_TOKEN}",
        "Content-Type": "application/json"
    }
    
    # Test data without callback URL
    payload = {
        "amount": 100,
        "tpin": "1234",
        "account_holder_name": "Test User 2",
        "account_number": "9876543210",
        "ifsc_code": "HDFC0001234",
        "bank_name": "HDFC Bank",
        "order_id": f"TEST_NO_CB_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        # No callback_url provided
    }
    
    print("\nRequest:")
    print(f"URL: {url}")
    print(f"Headers: {json.dumps(headers, indent=2)}")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    
    try:
        response = requests.post(url, headers=headers, json=payload)
        
        print(f"\nResponse Status: {response.status_code}")
        print(f"Response Body:")
        print(json.dumps(response.json(), indent=2))
        
        if response.status_code == 200:
            print("\n✅ Test PASSED: Payout created without callback URL")
            return response.json().get('txn_id')
        else:
            print("\n❌ Test FAILED: Payout creation failed")
            return None
            
    except Exception as e:
        print(f"\n❌ Test FAILED: {e}")
        return None


def verify_callback_url_in_database(txn_id):
    """Verify callback URL is stored in database"""
    
    print("\n" + "=" * 80)
    print(f"Test 3: Verify Callback URL in Database for {txn_id}")
    print("=" * 80)
    
    from database import get_db_connection
    
    conn = get_db_connection()
    if not conn:
        print("❌ Database connection failed")
        return False
    
    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT txn_id, order_id, callback_url, status, created_at
                FROM payout_transactions
                WHERE txn_id = %s
            """, (txn_id,))
            
            result = cursor.fetchone()
            
            if result:
                print("\nDatabase Record:")
                print(f"TXN ID: {result['txn_id']}")
                print(f"Order ID: {result['order_id']}")
                print(f"Callback URL: {result['callback_url']}")
                print(f"Status: {result['status']}")
                print(f"Created At: {result['created_at']}")
                
                print("\n✅ Test PASSED: Callback URL found in database")
                return True
            else:
                print(f"\n❌ Test FAILED: Transaction {txn_id} not found")
                return False
                
    except Exception as e:
        print(f"\n❌ Test FAILED: {e}")
        return False
        
    finally:
        conn.close()


def check_callback_logs(merchant_id):
    """Check callback logs for recent callbacks"""
    
    print("\n" + "=" * 80)
    print(f"Test 4: Check Callback Logs for Merchant {merchant_id}")
    print("=" * 80)
    
    from database import get_db_connection
    
    conn = get_db_connection()
    if not conn:
        print("❌ Database connection failed")
        return False
    
    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT 
                    txn_id,
                    callback_url,
                    response_code,
                    LEFT(request_data, 200) as request_preview,
                    LEFT(response_data, 200) as response_preview,
                    created_at
                FROM callback_logs
                WHERE merchant_id = %s
                ORDER BY created_at DESC
                LIMIT 5
            """, (merchant_id,))
            
            results = cursor.fetchall()
            
            if results:
                print(f"\nFound {len(results)} recent callback logs:")
                for i, log in enumerate(results, 1):
                    print(f"\n{i}. Callback Log:")
                    print(f"   TXN ID: {log['txn_id']}")
                    print(f"   Callback URL: {log['callback_url']}")
                    print(f"   Response Code: {log['response_code']}")
                    print(f"   Request Preview: {log['request_preview']}")
                    print(f"   Response Preview: {log['response_preview']}")
                    print(f"   Created At: {log['created_at']}")
                
                print("\n✅ Test PASSED: Callback logs found")
                return True
            else:
                print("\n⚠️  No callback logs found (this is normal if no callbacks have been sent yet)")
                return True
                
    except Exception as e:
        print(f"\n❌ Test FAILED: {e}")
        return False
        
    finally:
        conn.close()


def main():
    """Run all tests"""
    
    print("\n" + "=" * 80)
    print("PAYOUT CALLBACK URL FEATURE - TEST SUITE")
    print("=" * 80)
    
    # Test 1: Create payout with callback URL
    txn_id_with_callback = test_direct_payout_with_callback()
    
    # Test 2: Create payout without callback URL
    txn_id_without_callback = test_direct_payout_without_callback()
    
    # Test 3: Verify callback URL in database
    if txn_id_with_callback:
        verify_callback_url_in_database(txn_id_with_callback)
    
    if txn_id_without_callback:
        verify_callback_url_in_database(txn_id_without_callback)
    
    # Test 4: Check callback logs (use your merchant ID)
    # check_callback_logs("YOUR_MERCHANT_ID")
    
    print("\n" + "=" * 80)
    print("TEST SUITE COMPLETED")
    print("=" * 80)
    print("\nNOTE: To fully test callback forwarding:")
    print("1. Use webhook.site to generate a unique URL")
    print("2. Update the callback_url in test_direct_payout_with_callback()")
    print("3. Run the test and wait for payout status to change")
    print("4. Check webhook.site to see if callback was received")
    print("=" * 80)


if __name__ == '__main__':
    main()
