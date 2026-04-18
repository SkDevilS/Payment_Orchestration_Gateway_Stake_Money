"""
Mudrape Payment Gateway Integration Service - Updated 2026
Handles payin transactions through Mudrape's new API
Documentation: Mudrape Payment Gateway API Documentation
"""

import requests
import json
import os
import threading
import time
from datetime import datetime
from config import Config
from database import get_db_connection
import uuid

class MudrapeService:
    def __init__(self):
        self.base_url = Config.MUDRAPE_BASE_URL  # https://agentmudrape.com
        self.user_id = Config.MUDRAPE_USER_ID
        self.api_key = Config.MUDRAPE_API_KEY
        self.api_secret = Config.MUDRAPE_API_SECRET
    
    def get_headers(self):
        """Get request headers with authentication"""
        return {
            'x-user-id': self.user_id,
            'x-api-key': self.api_key,
            'x-api-secret': self.api_secret,
            'Content-Type': 'application/json'
        }
    
    def calculate_charges(self, amount, scheme_id, service_type='PAYIN'):
        """Calculate charges based on scheme"""
        try:
            conn = get_db_connection()
            if not conn:
                return None, None, None
            
            with conn.cursor() as cursor:
                # Get applicable charge
                cursor.execute("""
                    SELECT charge_value, charge_type
                    FROM commercial_charges
                    WHERE scheme_id = %s 
                    AND service_type = %s
                    AND %s BETWEEN min_amount AND max_amount
                    ORDER BY min_amount DESC
                    LIMIT 1
                """, (scheme_id, service_type, amount))
                
                charge_config = cursor.fetchone()
                
                if not charge_config:
                    # No charges configured
                    return 0.00, amount, 'FIXED'
                
                charge_type = charge_config['charge_type']
                charge_value = float(charge_config['charge_value'])
                
                if charge_type == 'PERCENTAGE':
                    charge_amount = (amount * charge_value) / 100
                else:  # FIXED
                    charge_amount = charge_value
                
                net_amount = amount - charge_amount
                
                return round(charge_amount, 2), round(net_amount, 2), charge_type
                
        except Exception as e:
            print(f"Calculate charges error: {e}")
            return None, None, None
        finally:
            if conn:
                conn.close()
    
    def create_payin_order(self, merchant_id, order_data):
        """
        Create payin order via Mudrape NEW API (2026)
        
        API Endpoint: POST /api/mudrape-payin/create-intent
        
        order_data should contain:
        - amount: Payment amount in INR
        - orderid: Unique order ID from merchant system
        - payee_fname: Customer's full name
        - payee_mobile: Customer's mobile number (10 digits)
        - payee_email: Customer's email
        - paymentRemark: Optional description (optional)
        """
        try:
            conn = get_db_connection()
            if not conn:
                return {'success': False, 'message': 'Database connection failed'}
            
            with conn.cursor() as cursor:
                # Get merchant details
                cursor.execute("""
                    SELECT merchant_id, full_name, email, scheme_id, is_active
                    FROM merchants
                    WHERE merchant_id = %s
                """, (merchant_id,))
                
                merchant = cursor.fetchone()
                
                if not merchant:
                    return {'success': False, 'message': 'Merchant not found'}
                
                if not merchant['is_active']:
                    return {'success': False, 'message': 'Merchant account is inactive'}
                
                # Validate amount
                amount = float(order_data.get('amount', 0))
                if amount <= 0:
                    return {'success': False, 'message': 'Invalid amount'}
                
                # Calculate charges
                charge_amount, net_amount, charge_type = self.calculate_charges(
                    amount, merchant['scheme_id']
                )
                
                if charge_amount is None:
                    return {'success': False, 'message': 'Failed to calculate charges'}
                
                # Generate internal transaction ID with MUD_ prefix
                txn_id = f"MUD_{merchant_id}_{order_data.get('orderid')}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
                
                # Prepare customer details
                customer_name = order_data.get('payee_fname', '')
                if order_data.get('payee_lname'):
                    customer_name = f"{customer_name} {order_data.get('payee_lname')}".strip()
                
                customer_phone = order_data.get('payee_mobile', '')
                customer_email = order_data.get('payee_email', '')
                order_id = order_data.get('orderid', '')
                payment_remark = order_data.get('paymentRemark') or order_data.get('productinfo') or f"Payment for Order {order_id}"
                
                # Call Mudrape Create Intent API
                url = f"{self.base_url}/api/mudrape-payin/create-intent"
                
                payload = {
                    'orderId': order_id,
                    'amount': amount,
                    'customerName': customer_name,
                    'customerPhone': customer_phone,
                    'paymentRemark': payment_remark
                }
                
                print(f"Creating Mudrape payin intent with payload: {payload}")
                
                response = requests.post(
                    url,
                    headers=self.get_headers(),
                    json=payload,
                    timeout=30
                )
                
                print(f"Mudrape API Response Status: {response.status_code}")
                print(f"Mudrape API Response: {response.text}")
                
                if response.status_code not in [200, 201]:
                    error_msg = f'Mudrape API error: {response.text}'
                    print(error_msg)
                    return {'success': False, 'message': error_msg}
                
                mudrape_response = response.json()
                
                if not mudrape_response.get('success'):
                    error_msg = mudrape_response.get('message', 'Intent creation failed')
                    print(f"Mudrape intent creation failed: {error_msg}")
                    return {'success': False, 'message': error_msg}
                
                # Extract data from response
                data = mudrape_response.get('data', {})
                
                payin_id = data.get('payinId')
                payin_reference_id = data.get('payinReferenceId')
                transaction_id = data.get('transactionId')
                intent_link = data.get('intentLink')
                mudrape_status = data.get('status', 'PENDING')
                merchant_reference_id = data.get('merchantReferenceId')
                channel = data.get('channel', 'INDICONNECT')
                created_at = data.get('createdAt')
                
                # Validate that we got the required data
                if not intent_link:
                    print(f"No intent link in response: {mudrape_response}")
                    return {'success': False, 'message': 'No payment link received from Mudrape'}
                
                # Extract callback URL from order_data
                callback_url = order_data.get('callbackurl') or order_data.get('callback_url')
                
                if not callback_url:
                    # Use default internal callback URL
                    base_url = os.getenv('BACKEND_URL', 'https://admin.moneyone.co.in')
                    callback_url = f"{base_url}/api/callback/mudrape/payin"
                    print(f"⚠ No callback URL provided, using default: {callback_url}")
                
                # Map Mudrape status to our internal status
                internal_status = 'INITIATED'
                if mudrape_status == 'PENDING':
                    internal_status = 'INITIATED'
                elif mudrape_status == 'SUCCESS':
                    internal_status = 'SUCCESS'
                elif mudrape_status == 'FAILED':
                    internal_status = 'FAILED'
                
                # Insert transaction record
                # Store payinReferenceId as order_id for status checks
                cursor.execute("""
                    INSERT INTO payin_transactions (
                        txn_id, merchant_id, order_id, amount, charge_amount, 
                        charge_type, net_amount, payee_name, payee_email, 
                        payee_mobile, product_info, status, pg_partner,
                        pg_txn_id, callback_url, created_at
                    ) VALUES (
                        %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW()
                    )
                """, (
                    txn_id, merchant_id, payin_reference_id, amount,
                    charge_amount, charge_type, net_amount,
                    customer_name, customer_email, customer_phone,
                    payment_remark, internal_status, 'Mudrape',
                    transaction_id, callback_url
                ))
                
                print(f"✓ Transaction created:")
                print(f"  - TXN ID: {txn_id}")
                print(f"  - Order ID (payinReferenceId): {payin_reference_id}")
                print(f"  - Merchant Order ID: {order_id}")
                print(f"  - Transaction ID: {transaction_id}")
                print(f"  - Callback URL: {callback_url}")
                
                conn.commit()
                
                # Schedule automatic status check after 60 seconds
                self.auto_check_status_after_delay(payin_reference_id, delay_seconds=60)
                print(f"✓ Scheduled automatic status check for {payin_reference_id} in 60 seconds")
                
                return {
                    'success': True,
                    'txn_id': txn_id,
                    'order_id': payin_reference_id,  # Return payinReferenceId as order_id
                    'merchant_order_id': order_id,  # Original merchant order ID
                    'amount': amount,
                    'charge_amount': charge_amount,
                    'net_amount': net_amount,
                    'upi_link': intent_link,  # UPI intent link
                    'intent_url': intent_link,  # Same as upi_link
                    'qr_string': intent_link,  # Can be used to generate QR
                    'payin_id': payin_id,
                    'payin_reference_id': payin_reference_id,
                    'transaction_id': transaction_id,
                    'channel': channel
                }
                
        except Exception as e:
            print(f"Create payin order error: {e}")
            import traceback
            traceback.print_exc()
            return {'success': False, 'message': f'Internal error: {str(e)}'}
        finally:
            if conn:
                conn.close()
    
    def check_payment_status(self, identifier):
        """
        Check payment status on Mudrape using NEW API (2026)
        
        API Endpoint: POST /api/mudrape-payin/status-check
        
        Args:
            identifier: Can be orderId, payinReferenceId, or transactionId
        
        Returns:
            dict: Status information
        """
        try:
            print(f"Checking Mudrape payin status for identifier: {identifier}")
            
            url = f"{self.base_url}/api/mudrape-payin/status-check"
            
            # Try different identifier types
            # First, try as payinReferenceId (most common)
            payload = {'payinReferenceId': identifier}
            
            print(f"Request URL: {url}")
            print(f"Request Payload: {payload}")
            
            response = requests.post(
                url,
                headers=self.get_headers(),
                json=payload,
                timeout=30
            )
            
            print(f"Response: {response.status_code} - {response.text[:500]}")
            
            # If not found, try as orderId
            if response.status_code == 404 or not response.json().get('success'):
                print(f"Not found with payinReferenceId, trying orderId...")
                payload = {'orderId': identifier}
                
                response = requests.post(
                    url,
                    headers=self.get_headers(),
                    json=payload,
                    timeout=30
                )
                
                print(f"Response: {response.status_code} - {response.text[:500]}")
            
            # If still not found, try as transactionId
            if response.status_code == 404 or not response.json().get('success'):
                print(f"Not found with orderId, trying transactionId...")
                payload = {'transactionId': identifier}
                
                response = requests.post(
                    url,
                    headers=self.get_headers(),
                    json=payload,
                    timeout=30
                )
                
                print(f"Response: {response.status_code} - {response.text[:500]}")
            
            if response.status_code not in [200, 201]:
                return {
                    'success': False,
                    'message': f'Transaction not found in Mudrape',
                    'note': 'The transaction may not exist or payment not initiated yet'
                }
            
            mudrape_response = response.json()
            
            if not mudrape_response.get('success'):
                return {
                    'success': False,
                    'message': mudrape_response.get('message', 'Status check failed')
                }
            
            # Extract data from response
            data = mudrape_response.get('data', {})
            
            # Extract status
            status = data.get('status', 'PENDING')
            if status == 'PENDING':
                status = 'INITIATED'  # Map PENDING to INITIATED
            else:
                status = status.upper()
            
            # Extract timestamps
            created_at = data.get('createdAt')
            updated_at = data.get('updatedAt')
            transacted_at = data.get('transactedAt')
            
            # Extract payment details
            bank_transaction_id = data.get('bankTransactionId')
            bank_reference_number = data.get('bankReferenceNumber')
            
            result = {
                'success': True,
                'status': status,
                'payinId': data.get('payinId'),
                'payinReferenceId': data.get('payinReferenceId'),
                'orderId': data.get('orderId'),
                'transactionId': data.get('transactionId'),
                'amount': data.get('amount'),
                'channel': data.get('channel'),
                'bankTransactionId': bank_transaction_id,
                'bankReferenceNumber': bank_reference_number,
                'utr': bank_reference_number or bank_transaction_id,  # Use bank reference as UTR
                'payment_mode': 'UPI',
                'created_at': created_at,
                'transacted_at': transacted_at,
                'completed_at': transacted_at if status == 'SUCCESS' else None,
                'message': mudrape_response.get('message', 'Status retrieved successfully')
            }
            
            print(f"Parsed Mudrape Status: {result}")
            
            return result
            
        except Exception as e:
            print(f"Check payment status error: {e}")
            import traceback
            traceback.print_exc()
            return {'success': False, 'message': f'Status check error: {str(e)}'}
    
    def auto_check_status_after_delay(self, order_id, delay_seconds=60):
        """
        Automatically check payment status after a delay
        This ensures status gets updated even if callback fails
        
        Args:
            order_id: The order_id (payinReferenceId) to check
            delay_seconds: Delay before checking (default 60 seconds)
        """
        def check_status_task():
            try:
                print(f"[Auto Status Check] Waiting {delay_seconds} seconds before checking {order_id}...")
                time.sleep(delay_seconds)
                
                print(f"[Auto Status Check] Checking status for {order_id}...")
                
                # Get transaction from database
                conn = get_db_connection()
                if not conn:
                    print(f"[Auto Status Check] Database connection failed")
                    return
                
                try:
                    with conn.cursor() as cursor:
                        cursor.execute("""
                            SELECT txn_id, order_id, merchant_id, status, pg_txn_id, net_amount, charge_amount
                            FROM payin_transactions
                            WHERE order_id = %s AND pg_partner = 'Mudrape'
                        """, (order_id,))
                        
                        txn = cursor.fetchone()
                        
                        if not txn:
                            print(f"[Auto Status Check] Transaction not found: {order_id}")
                            return
                        
                        # Only check if still pending
                        if txn['status'] not in ['INITIATED', 'PENDING']:
                            print(f"[Auto Status Check] Transaction already {txn['status']}, skipping")
                            return
                        
                        # Use order_id (payinReferenceId) for status check
                        identifier = order_id
                        
                        print(f"[Auto Status Check] Checking Mudrape with identifier: {identifier}")
                        
                        # Check status from Mudrape
                        status_result = self.check_payment_status(identifier)
                        
                        if not status_result.get('success'):
                            print(f"[Auto Status Check] Status check failed: {status_result.get('message')}")
                            return
                        
                        mudrape_status = status_result.get('status', '').upper()
                        print(f"[Auto Status Check] Mudrape status: {mudrape_status}")
                        
                        # Update if status changed to SUCCESS
                        if mudrape_status == 'SUCCESS' and txn['status'] != 'SUCCESS':
                            print(f"[Auto Status Check] Updating {txn['txn_id']} to SUCCESS")
                            
                            # Update transaction
                            cursor.execute("""
                                UPDATE payin_transactions
                                SET status = 'SUCCESS',
                                    bank_ref_no = %s,
                                    pg_txn_id = %s,
                                    payment_mode = 'UPI',
                                    completed_at = NOW(),
                                    updated_at = NOW()
                                WHERE txn_id = %s
                            """, (status_result.get('utr'), status_result.get('transactionId'), txn['txn_id']))
                            
                            # Check if wallet already credited (idempotency)
                            cursor.execute("""
                                SELECT COUNT(*) as count FROM merchant_wallet_transactions
                                WHERE reference_id = %s AND txn_type = 'UNSETTLED_CREDIT'
                            """, (txn['txn_id'],))
                            
                            wallet_already_credited = cursor.fetchone()['count'] > 0
                            
                            if not wallet_already_credited:
                                # Credit merchant unsettled wallet
                                from wallet_service import wallet_service as wallet_svc
                                wallet_result = wallet_svc.credit_unsettled_wallet(
                                    merchant_id=txn['merchant_id'],
                                    amount=float(txn['net_amount']),
                                    description=f"PayIn received (Mudrape Auto) - {order_id}",
                                    reference_id=txn['txn_id']
                                )
                                
                                if wallet_result['success']:
                                    print(f"[Auto Status Check] ✓ Merchant wallet credited: ₹{txn['net_amount']}")
                                else:
                                    print(f"[Auto Status Check] ✗ Failed to credit merchant wallet: {wallet_result.get('message')}")
                                
                                # Credit admin unsettled wallet
                                admin_wallet_result = wallet_svc.credit_admin_unsettled_wallet(
                                    admin_id='admin',
                                    amount=float(txn['charge_amount']),
                                    description=f"PayIn charge (Mudrape Auto) - {order_id}",
                                    reference_id=txn['txn_id']
                                )
                                
                                if admin_wallet_result['success']:
                                    print(f"[Auto Status Check] ✓ Admin wallet credited: ₹{txn['charge_amount']}")
                                else:
                                    print(f"[Auto Status Check] ✗ Failed to credit admin wallet: {admin_wallet_result.get('message')}")
                            else:
                                print(f"[Auto Status Check] ⚠ Wallet already credited, skipping")
                            
                            conn.commit()
                            print(f"[Auto Status Check] ✓ Successfully updated {txn['txn_id']} to SUCCESS")
                        
                        elif mudrape_status == 'FAILED' and txn['status'] != 'FAILED':
                            print(f"[Auto Status Check] Updating {txn['txn_id']} to FAILED")
                            
                            cursor.execute("""
                                UPDATE payin_transactions
                                SET status = 'FAILED',
                                    pg_txn_id = %s,
                                    completed_at = NOW(),
                                    updated_at = NOW()
                                WHERE txn_id = %s
                            """, (status_result.get('transactionId'), txn['txn_id']))
                            
                            conn.commit()
                            print(f"[Auto Status Check] ✓ Updated {txn['txn_id']} to FAILED")
                        else:
                            print(f"[Auto Status Check] Status unchanged: {mudrape_status}")
                        
                finally:
                    conn.close()
                    
            except Exception as e:
                print(f"[Auto Status Check] Error: {e}")
                import traceback
                traceback.print_exc()
        
        # Start background thread
        thread = threading.Thread(target=check_status_task, daemon=True)
        thread.start()
        print(f"[Auto Status Check] Scheduled status check for {order_id} in {delay_seconds} seconds")


# Create singleton instance
mudrape_service = MudrapeService()
