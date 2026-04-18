"""
Mudrape Payin Webhook/Callback Handler - Updated 2026
Handles real-time payment status updates from Mudrape
"""

from flask import Blueprint, request, jsonify
from database import get_db_connection
from datetime import datetime

mudrape_callback_bp = Blueprint('mudrape_callback', __name__, url_prefix='/api/callback/mudrape')

@mudrape_callback_bp.route('/payin', methods=['POST'])
def mudrape_payin_webhook():
    """
    Mudrape Payin Webhook Handler
    
    Receives real-time payment status updates from Mudrape
    
    Expected Webhook Payload:
    {
        "payinId": "clx1234567890abcdef",
        "orderId": "ORDER123456",
        "externalTxnId": "TXN_IND_1712345678",
        "amount": 100.50,
        "status": "SUCCESS",
        "bankTransactionId": "312345678901",
        "bankReferenceNumber": "BNK123456789",
        "channel": "INDICONNECT",
        "customerName": "John Doe",
        "timestamp": "2026-04-11T10:35:00.000Z",
        "provider": "INDICONNECT"
    }
    """
    try:
        # Get webhook payload
        webhook_data = request.get_json()
        
        print(f"[Mudrape Webhook] Received callback:")
        print(f"Payload: {webhook_data}")
        
        if not webhook_data:
            print(f"[Mudrape Webhook] ✗ No payload received")
            return jsonify({'success': False, 'message': 'No payload received'}), 400
        
        # Extract data from webhook
        payin_id = webhook_data.get('payinId')
        order_id = webhook_data.get('orderId')  # This is merchant's original order ID
        external_txn_id = webhook_data.get('externalTxnId')
        amount = webhook_data.get('amount')
        status = webhook_data.get('status', '').upper()
        bank_transaction_id = webhook_data.get('bankTransactionId')
        bank_reference_number = webhook_data.get('bankReferenceNumber')
        channel = webhook_data.get('channel')
        customer_name = webhook_data.get('customerName')
        timestamp = webhook_data.get('timestamp')
        provider = webhook_data.get('provider')
        
        print(f"[Mudrape Webhook] Parsed data:")
        print(f"  - Order ID: {order_id}")
        print(f"  - External Txn ID: {external_txn_id}")
        print(f"  - Status: {status}")
        print(f"  - Amount: {amount}")
        print(f"  - Bank Ref: {bank_reference_number}")
        
        # Validate required fields
        if not order_id:
            print(f"[Mudrape Webhook] ✗ Missing orderId")
            return jsonify({'success': False, 'message': 'Missing orderId'}), 400
        
        if not status:
            print(f"[Mudrape Webhook] ✗ Missing status")
            return jsonify({'success': False, 'message': 'Missing status'}), 400
        
        # Map Mudrape status to internal status
        internal_status = status
        if status == 'PENDING':
            internal_status = 'INITIATED'
        elif status not in ['SUCCESS', 'FAILED']:
            internal_status = 'INITIATED'
        
        # Get database connection
        conn = get_db_connection()
        if not conn:
            print(f"[Mudrape Webhook] ✗ Database connection failed")
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        try:
            with conn.cursor() as cursor:
                # Find transaction by order_id (which stores payinReferenceId)
                # We need to search by the merchant's original order ID or by our stored order_id
                cursor.execute("""
                    SELECT txn_id, merchant_id, order_id, amount, net_amount, charge_amount, status
                    FROM payin_transactions
                    WHERE (order_id = %s OR txn_id LIKE %s) AND pg_partner = 'Mudrape'
                    ORDER BY created_at DESC
                    LIMIT 1
                """, (order_id, f"%{order_id}%"))
                
                txn = cursor.fetchone()
                
                if not txn:
                    print(f"[Mudrape Webhook] ✗ Transaction not found for order_id: {order_id}")
                    return jsonify({'success': False, 'message': 'Transaction not found'}), 404
                
                print(f"[Mudrape Webhook] Found transaction: {txn['txn_id']}")
                print(f"[Mudrape Webhook] Current status: {txn['status']}")
                print(f"[Mudrape Webhook] New status: {internal_status}")
                
                # Check if status already final
                if txn['status'] in ['SUCCESS', 'FAILED']:
                    print(f"[Mudrape Webhook] ⚠ Transaction already in final state: {txn['status']}")
                    return jsonify({'success': True, 'message': 'Transaction already processed'}), 200
                
                # Update transaction status
                if internal_status == 'SUCCESS':
                    print(f"[Mudrape Webhook] Updating transaction to SUCCESS")
                    
                    cursor.execute("""
                        UPDATE payin_transactions
                        SET status = 'SUCCESS',
                            bank_ref_no = %s,
                            pg_txn_id = %s,
                            payment_mode = 'UPI',
                            completed_at = NOW(),
                            updated_at = NOW()
                        WHERE txn_id = %s
                    """, (bank_reference_number or bank_transaction_id, external_txn_id, txn['txn_id']))
                    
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
                            description=f"PayIn received (Mudrape) - {order_id}",
                            reference_id=txn['txn_id']
                        )
                        
                        if wallet_result['success']:
                            print(f"[Mudrape Webhook] ✓ Merchant wallet credited: ₹{txn['net_amount']}")
                        else:
                            print(f"[Mudrape Webhook] ✗ Failed to credit merchant wallet: {wallet_result.get('message')}")
                        
                        # Credit admin unsettled wallet
                        admin_wallet_result = wallet_svc.credit_admin_unsettled_wallet(
                            admin_id='admin',
                            amount=float(txn['charge_amount']),
                            description=f"PayIn charge (Mudrape) - {order_id}",
                            reference_id=txn['txn_id']
                        )
                        
                        if admin_wallet_result['success']:
                            print(f"[Mudrape Webhook] ✓ Admin wallet credited: ₹{txn['charge_amount']}")
                        else:
                            print(f"[Mudrape Webhook] ✗ Failed to credit admin wallet: {admin_wallet_result.get('message')}")
                    else:
                        print(f"[Mudrape Webhook] ⚠ Wallet already credited, skipping")
                    
                    conn.commit()
                    print(f"[Mudrape Webhook] ✓ Transaction updated to SUCCESS")
                    
                elif internal_status == 'FAILED':
                    print(f"[Mudrape Webhook] Updating transaction to FAILED")
                    
                    cursor.execute("""
                        UPDATE payin_transactions
                        SET status = 'FAILED',
                            pg_txn_id = %s,
                            completed_at = NOW(),
                            updated_at = NOW()
                        WHERE txn_id = %s
                    """, (external_txn_id, txn['txn_id']))
                    
                    conn.commit()
                    print(f"[Mudrape Webhook] ✓ Transaction updated to FAILED")
                
                else:
                    # Status is still PENDING/INITIATED
                    print(f"[Mudrape Webhook] Status still pending, updating pg_txn_id")
                    
                    cursor.execute("""
                        UPDATE payin_transactions
                        SET pg_txn_id = %s,
                            updated_at = NOW()
                        WHERE txn_id = %s
                    """, (external_txn_id, txn['txn_id']))
                    
                    conn.commit()
                
                # Send callback to merchant if callback_url exists
                cursor.execute("""
                    SELECT callback_url FROM payin_transactions WHERE txn_id = %s
                """, (txn['txn_id'],))
                
                callback_record = cursor.fetchone()
                if callback_record and callback_record.get('callback_url'):
                    merchant_callback_url = callback_record['callback_url']
                    
                    # Don't send callback to our own internal URL
                    if 'moneyone.co.in' not in merchant_callback_url and 'localhost' not in merchant_callback_url:
                        print(f"[Mudrape Webhook] Forwarding callback to merchant: {merchant_callback_url}")
                        
                        try:
                            import requests
                            callback_payload = {
                                'txn_id': txn['txn_id'],
                                'order_id': order_id,
                                'status': internal_status,
                                'amount': amount,
                                'bank_ref_no': bank_reference_number or bank_transaction_id,
                                'pg_txn_id': external_txn_id,
                                'timestamp': timestamp
                            }
                            
                            callback_response = requests.post(
                                merchant_callback_url,
                                json=callback_payload,
                                timeout=10
                            )
                            
                            print(f"[Mudrape Webhook] Merchant callback response: {callback_response.status_code}")
                        except Exception as callback_error:
                            print(f"[Mudrape Webhook] ⚠ Failed to forward callback to merchant: {callback_error}")
                
                return jsonify({
                    'success': True,
                    'message': 'Webhook processed successfully'
                }), 200
                
        finally:
            conn.close()
            
    except Exception as e:
        print(f"[Mudrape Webhook] ✗ Error processing webhook: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': 'Internal server error'}), 500


@mudrape_callback_bp.route('/test', methods=['GET', 'POST'])
def test_webhook():
    """Test endpoint to verify webhook is accessible"""
    return jsonify({
        'success': True,
        'message': 'Mudrape webhook endpoint is active',
        'timestamp': datetime.now().isoformat()
    }), 200
