#!/usr/bin/env python3
"""
Test ViyonaPay 401 retry logic
This script simulates a 401 error scenario to verify automatic token refresh
"""

import sys
from unittest.mock import Mock, patch, MagicMock
from viyonapay_service import ViyonapayService

def test_401_retry_logic():
    """Test that 401 errors trigger automatic token refresh and retry"""
    
    print("Testing ViyonaPay 401 retry logic...")
    print("=" * 60)
    
    # Create service instance
    service = ViyonapayService()
    
    # Mock the requests.post to simulate 401 then success
    with patch('viyonapay_service.requests.post') as mock_post:
        # First call returns 401, second call returns 200
        mock_response_401 = Mock()
        mock_response_401.status_code = 401
        mock_response_401.json.return_value = {'error': 'Unauthorized'}
        
        mock_response_200 = Mock()
        mock_response_200.status_code = 200
        mock_response_200.json.return_value = {
            'response_status': 1,
            'encrypted_data': 'mock_encrypted_data'
        }
        
        # Configure mock to return 401 first, then 200
        mock_post.side_effect = [mock_response_401, mock_response_200]
        
        # Mock the token generation
        with patch.object(service, 'generate_access_token') as mock_token:
            mock_token.return_value = 'mock_token_123'
            
            # Mock encryption/decryption methods
            with patch.object(service, '_generate_session_key') as mock_session:
                mock_session.return_value = b'mock_session_key'
                
                with patch.object(service, '_encrypt_session_key') as mock_encrypt_key:
                    mock_encrypt_key.return_value = 'mock_encrypted_key'
                    
                    with patch.object(service, '_encrypt_data') as mock_encrypt:
                        mock_encrypt.return_value = 'mock_encrypted_data'
                        
                        with patch.object(service, '_sign_request') as mock_sign:
                            mock_sign.return_value = 'mock_signature'
                            
                            with patch.object(service, '_decrypt_data') as mock_decrypt:
                                mock_decrypt.return_value = {
                                    'response_body': {
                                        'payment_intent_id': 'TEST123',
                                        'payment_url': 'https://test.com/pay',
                                        'status': 'PENDING'
                                    }
                                }
                                
                                with patch('viyonapay_service.get_db_connection') as mock_db:
                                    # Mock database connection
                                    mock_conn = MagicMock()
                                    mock_cursor = MagicMock()
                                    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
                                    
                                    # Mock merchant query
                                    mock_cursor.fetchone.side_effect = [
                                        {
                                            'merchant_id': '9540034848',
                                            'full_name': 'Test Merchant',
                                            'email': 'test@example.com',
                                            'scheme_id': 1,
                                            'is_active': True
                                        },
                                        {
                                            'charge_value': 2.0,
                                            'charge_type': 'PERCENTAGE'
                                        }
                                    ]
                                    
                                    mock_db.return_value = mock_conn
                                    
                                    # Test order data
                                    order_data = {
                                        'amount': 1000,
                                        'orderid': 'TEST_ORDER_123',
                                        'payee_fname': 'John',
                                        'payee_lname': 'Doe',
                                        'payee_email': 'john@example.com',
                                        'payee_mobile': '9876543210',
                                        'productinfo': 'Test Product'
                                    }
                                    
                                    # Call create_payin_order
                                    result = service.create_payin_order('9540034848', order_data)
                                    
                                    print("\n✅ Test Results:")
                                    print(f"  - API called {mock_post.call_count} times (expected: 2)")
                                    print(f"  - Token generated {mock_token.call_count} times (expected: 2)")
                                    print(f"  - Result success: {result.get('success')}")
                                    
                                    # Verify retry happened
                                    assert mock_post.call_count == 2, "Should call API twice (401 + retry)"
                                    assert mock_token.call_count == 2, "Should generate token twice (initial + refresh)"
                                    
                                    # Verify force_refresh was called on second token generation
                                    calls = mock_token.call_args_list
                                    assert len(calls) == 2, "Should have 2 token generation calls"
                                    assert calls[1][1].get('force_refresh') == True, "Second call should use force_refresh=True"
                                    
                                    print("\n✅ All assertions passed!")
                                    print("  - 401 error triggered automatic token refresh")
                                    print("  - Request was retried with new token")
                                    print("  - force_refresh=True was used on retry")
    
    print("\n" + "=" * 60)
    print("✅ Test completed successfully!")
    return True

if __name__ == '__main__':
    try:
        test_401_retry_logic()
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
