"""
Manual Reconciliation Routes
Handles manual reconciliation of failed transactions
"""

from flask import Blueprint, request, jsonify
from functools import wraps
import jwt
from datetime import datetime, timedelta
from database import get_db_connection
from callback_forwarder import forward_payout_callback
from config import Config
import requests
import json

reconciliation_bp = Blueprint('reconciliation', __name__)

# JWT Secret (from Config)
JWT_SECRET = Config.JWT_SECRET_KEY

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({'success': False, 'message': 'Token is missing'}), 401
        
        try:
            # Remove 'Bearer ' prefix if present
            if token.startswith('Bearer '):
                token = token[7:]
            
            data = jwt.decode(token, JWT_SECRET, algorithms=['HS256'])
            request.admin_id = data.get('admin_id')
        except jwt.ExpiredSignatureError:
            return jsonify({'success': False, 'message': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'success': False, 'message': 'Invalid token'}), 401
        
        return f(*args, **kwargs)
    
    return decorated


@reconciliation_bp.route('/transactions', methods=['GET'])
@token_required
def get_reconciliation_transactions():
    """
    Get transactions for reconciliation based on filters with pagination
    """
    try:
        merchant_id = request.args.get('merchant_id')
        transaction_type = request.args.get('transaction_type', 'payin')
        from_date = request.args.get('from_date')
        to_date = request.args.get('to_date')
        from_time = request.args.get('from_time', '00:00')
        to_time = request.args.get('to_time', '23:59')
        
        # Pagination parameters with better error handling
        try:
            page = int(request.args.get('page', 1))
        except (ValueError, TypeError) as e:
            print(f"⚠️  Invalid page parameter: {request.args.get('page')} - Error: {e}")
            page = 1
        
        try:
            limit = int(request.args.get('limit', 100))
        except (ValueError, TypeError) as e:
            print(f"⚠️  Invalid limit parameter: {request.args.get('limit')} - Error: {e}")
            limit = 100
        
        # Validate limit (max 50000)
        if limit > 50000:
            limit = 50000
        
        # Ensure positive values
        if page < 1:
            page = 1
        if limit < 1:
            limit = 100
        
        offset = (page - 1) * limit
        
        if not merchant_id:
            return jsonify({
                'success': False,
                'message': 'Merchant ID is required'
            }), 400
        
        if not from_date or not to_date:
            return jsonify({
                'success': False,
                'message': 'Date range is required'
            }), 400
        
        conn = get_db_connection()
        if not conn:
            return jsonify({
                'success': False,
                'message': 'Database connection failed'
            }), 500
        
        try:
            with conn.cursor() as cursor:
                # Explicitly convert from UTC to IST before date extraction
                # Database stores timestamps in UTC, so we convert '+00:00' to '+05:30' (IST)
                
                if transaction_type == 'payin':
                    # Count total records first
                    count_query = """
                        SELECT COUNT(*) as total
                        FROM payin_transactions
                        WHERE merchant_id = %s
                        AND status = 'INITIATED'
                    """
                    count_params = [merchant_id]
                    
                    if from_date:
                        count_query += " AND DATE(CONVERT_TZ(created_at, '+00:00', '+05:30')) >= %s"
                        count_params.append(from_date)
                    
                    if to_date:
                        count_query += " AND DATE(CONVERT_TZ(created_at, '+00:00', '+05:30')) <= %s"
                        count_params.append(to_date)
                    
                    cursor.execute(count_query, tuple(count_params))
                    total_count = cursor.fetchone()['total']
                    
                    # Get INITIATED payins with explicit UTC to IST conversion and pagination
                    query = """
                        SELECT 
                            txn_id,
                            order_id,
                            merchant_id,
                            amount,
                            status,
                            payee_name,
                            payee_mobile,
                            payee_email,
                            payment_mode,
                            callback_url,
                            created_at
                        FROM payin_transactions
                        WHERE merchant_id = %s
                        AND status = 'INITIATED'
                    """
                    params = [merchant_id]
                    
                    # Add date filters with explicit UTC to IST conversion
                    # CONVERT_TZ(created_at, '+00:00', '+05:30') converts UTC to IST
                    if from_date:
                        query += " AND DATE(CONVERT_TZ(created_at, '+00:00', '+05:30')) >= %s"
                        params.append(from_date)
                    
                    if to_date:
                        query += " AND DATE(CONVERT_TZ(created_at, '+00:00', '+05:30')) <= %s"
                        params.append(to_date)
                    
                    query += " ORDER BY created_at DESC LIMIT %s OFFSET %s"
                    params.extend([limit, offset])
                    cursor.execute(query, tuple(params))
                else:
                    # Count total records first
                    count_query = """
                        SELECT COUNT(*) as total
                        FROM payout_transactions
                        WHERE merchant_id = %s
                        AND status IN ('QUEUED', 'INITIATED')
                    """
                    count_params = [merchant_id]
                    
                    if from_date:
                        count_query += " AND DATE(CONVERT_TZ(created_at, '+00:00', '+05:30')) >= %s"
                        count_params.append(from_date)
                    
                    if to_date:
                        count_query += " AND DATE(CONVERT_TZ(created_at, '+00:00', '+05:30')) <= %s"
                        count_params.append(to_date)
                    
                    cursor.execute(count_query, tuple(count_params))
                    total_count = cursor.fetchone()['total']
                    
                    # Get QUEUED and INITIATED payouts with explicit UTC to IST conversion and pagination
                    query = """
                        SELECT 
                            txn_id,
                            order_id,
                            merchant_id,
                            amount,
                            status,
                            bene_name,
                            bene_mobile,
                            bene_email,
                            account_no,
                            vpa,
                            callback_url,
                            created_at
                        FROM payout_transactions
                        WHERE merchant_id = %s
                        AND status IN ('QUEUED', 'INITIATED')
                    """
                    params = [merchant_id]
                    
                    # Add date filters with explicit UTC to IST conversion
                    # CONVERT_TZ(created_at, '+00:00', '+05:30') converts UTC to IST
                    if from_date:
                        query += " AND DATE(CONVERT_TZ(created_at, '+00:00', '+05:30')) >= %s"
                        params.append(from_date)
                    
                    if to_date:
                        query += " AND DATE(CONVERT_TZ(created_at, '+00:00', '+05:30')) <= %s"
                        params.append(to_date)
                    
                    query += " ORDER BY created_at DESC LIMIT %s OFFSET %s"
                    params.extend([limit, offset])
                    cursor.execute(query, tuple(params))
                
                transactions = cursor.fetchall()
                
                total_pages = (total_count + limit - 1) // limit  # Ceiling division
                
                return jsonify({
                    'success': True,
                    'transactions': transactions,
                    'pagination': {
                        'current_page': page,
                        'total_pages': total_pages,
                        'total_count': total_count,
                        'limit': limit,
                        'has_next': page < total_pages,
                        'has_prev': page > 1
                    }
                })
        
        finally:
            conn.close()
    
    except Exception as e:
        print(f"❌ Get reconciliation transactions error: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@reconciliation_bp.route('/search-transaction', methods=['GET'])
@token_required
def search_transaction():
    """
    Search for a specific transaction by txn_id, order_id, reference_id, or utr/bank_ref_no
    Returns transaction with any status (INITIATED, SUCCESS, FAILED, etc.)
    """
    try:
        search_query = request.args.get('search_query', '').strip()
        transaction_type = request.args.get('transaction_type', 'payin')
        
        if not search_query:
            return jsonify({
                'success': False,
                'message': 'Search query is required'
            }), 400
        
        conn = get_db_connection()
        if not conn:
            return jsonify({
                'success': False,
                'message': 'Database connection failed'
            }), 500
        
        try:
            with conn.cursor() as cursor:
                if transaction_type == 'payin':
                    # Search in payin_transactions by txn_id, order_id, or bank_ref_no (UTR)
                    cursor.execute("""
                        SELECT 
                            txn_id,
                            order_id,
                            merchant_id,
                            amount,
                            status,
                            payee_name,
                            payee_mobile,
                            payee_email,
                            payment_mode,
                            bank_ref_no,
                            callback_url,
                            error_message,
                            created_at,
                            completed_at
                        FROM payin_transactions
                        WHERE txn_id = %s 
                           OR order_id = %s 
                           OR bank_ref_no = %s
                        ORDER BY created_at DESC
                        LIMIT 10
                    """, (search_query, search_query, search_query))
                else:
                    # Search in payout_transactions by txn_id, order_id, reference_id, or utr
                    cursor.execute("""
                        SELECT 
                            txn_id,
                            order_id,
                            reference_id,
                            merchant_id,
                            amount,
                            status,
                            bene_name,
                            bene_mobile,
                            bene_email,
                            account_no,
                            vpa,
                            utr,
                            callback_url,
                            error_message,
                            created_at,
                            completed_at
                        FROM payout_transactions
                        WHERE txn_id = %s 
                           OR order_id = %s 
                           OR reference_id = %s 
                           OR utr = %s
                        ORDER BY created_at DESC
                        LIMIT 10
                    """, (search_query, search_query, search_query, search_query))
                
                transactions = cursor.fetchall()
                
                return jsonify({
                    'success': True,
                    'transactions': transactions,
                    'count': len(transactions)
                })
        
        finally:
            conn.close()
    
    except Exception as e:
        print(f"❌ Search transaction error: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@reconciliation_bp.route('/update-transaction-status', methods=['POST'])
@token_required
def update_transaction_status():
    """
    Update transaction status and send callback
    Can mark SUCCESS transactions as FAILED with a reason
    """
    try:
        data = request.get_json()
        txn_id = data.get('txn_id')
        transaction_type = data.get('transaction_type', 'payin')
        new_status = data.get('new_status', 'FAILED')
        reason = data.get('reason', '')
        
        if not txn_id:
            return jsonify({
                'success': False,
                'message': 'Transaction ID is required'
            }), 400
        
        if not reason and new_status == 'FAILED':
            return jsonify({
                'success': False,
                'message': 'Reason is required when marking as FAILED'
            }), 400
        
        conn = get_db_connection()
        if not conn:
            return jsonify({
                'success': False,
                'message': 'Database connection failed'
            }), 500
        
        try:
            with conn.cursor() as cursor:
                if transaction_type == 'payin':
                    result = update_payin_status(cursor, conn, txn_id, new_status, reason)
                else:
                    result = update_payout_status(cursor, conn, txn_id, new_status, reason)
                
                if result['success']:
                    return jsonify(result)
                else:
                    return jsonify(result), 400
        
        finally:
            conn.close()
    
    except Exception as e:
        print(f"❌ Update transaction status error: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@reconciliation_bp.route('/bulk-process-failed', methods=['POST'])
@token_required
def bulk_process_failed():
    """
    Bulk process transactions as FAILED and send callbacks
    """
    try:
        data = request.get_json()
        txn_ids = data.get('txn_ids', [])
        transaction_type = data.get('transaction_type', 'payin')
        
        if not txn_ids:
            return jsonify({
                'success': False,
                'message': 'No transaction IDs provided'
            }), 400
        
        conn = get_db_connection()
        if not conn:
            return jsonify({
                'success': False,
                'message': 'Database connection failed'
            }), 500
        
        processed_count = 0
        failed_count = 0
        results = []
        
        try:
            with conn.cursor() as cursor:
                for txn_id in txn_ids:
                    try:
                        if transaction_type == 'payin':
                            # Process payin
                            result = process_failed_payin(cursor, conn, txn_id)
                        else:
                            # Process payout
                            result = process_failed_payout(cursor, conn, txn_id)
                        
                        if result['success']:
                            processed_count += 1
                        else:
                            failed_count += 1
                        
                        results.append({
                            'txn_id': txn_id,
                            'success': result['success'],
                            'message': result.get('message', '')
                        })
                    
                    except Exception as e:
                        print(f"❌ Error processing {txn_id}: {e}")
                        failed_count += 1
                        results.append({
                            'txn_id': txn_id,
                            'success': False,
                            'message': str(e)
                        })
            
            return jsonify({
                'success': True,
                'processed_count': processed_count,
                'failed_count': failed_count,
                'results': results
            })
        
        finally:
            conn.close()
    
    except Exception as e:
        print(f"❌ Bulk process failed error: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


def update_payin_status(cursor, conn, txn_id, new_status, reason):
    """
    Update payin transaction status and send callback
    Includes wallet credit for SUCCESS status
    """
    try:
        # Get transaction details
        cursor.execute("""
            SELECT 
                txn_id,
                order_id,
                merchant_id,
                amount,
                charge_amount,
                net_amount,
                status,
                callback_url,
                payee_name,
                payee_mobile,
                payee_email
            FROM payin_transactions
            WHERE txn_id = %s
        """, (txn_id,))
        
        txn = cursor.fetchone()
        
        if not txn:
            return {'success': False, 'message': 'Transaction not found'}
        
        old_status = txn['status']
        
        # Check if status change is valid
        if old_status == new_status:
            return {'success': False, 'message': f'Transaction is already in {new_status} status'}
        
        # Update transaction status
        error_message = reason if reason else f'Status changed from {old_status} to {new_status} via manual reconciliation'
        
        if new_status == 'FAILED':
            cursor.execute("""
                UPDATE payin_transactions
                SET 
                    status = 'FAILED',
                    remarks = %s,
                    error_message = %s,
                    completed_at = NOW()
                WHERE txn_id = %s
            """, (reason, f'Manual reconciliation: {reason}', txn_id))
        else:  # SUCCESS
            cursor.execute("""
                UPDATE payin_transactions
                SET 
                    status = 'SUCCESS',
                    remarks = %s,
                    completed_at = NOW()
                WHERE txn_id = %s
            """, (reason or 'Manual reconciliation - marked as success', txn_id))
            
            # Credit unsettled wallet for SUCCESS
            cursor.execute("""
                UPDATE merchant_wallet
                SET unsettled_balance = unsettled_balance + %s
                WHERE merchant_id = %s
            """, (txn['net_amount'], txn['merchant_id']))
            
            # Log wallet transaction
            wallet_txn_id = f"MWT{datetime.now().strftime('%Y%m%d%H%M%S%f')[:17]}"
            cursor.execute("""
                SELECT unsettled_balance FROM merchant_wallet WHERE merchant_id = %s
            """, (txn['merchant_id'],))
            wallet_result = cursor.fetchone()
            balance_after = wallet_result['unsettled_balance'] if wallet_result else txn['net_amount']
            
            cursor.execute("""
                INSERT INTO merchant_wallet_transactions 
                (merchant_id, txn_id, txn_type, amount, balance_before, balance_after, description, reference_id)
                VALUES (%s, %s, 'UNSETTLED_CREDIT', %s, %s, %s, %s, %s)
            """, (
                txn['merchant_id'], 
                wallet_txn_id, 
                txn['net_amount'], 
                balance_after - txn['net_amount'], 
                balance_after,
                f'Manual reconciliation payin credit - {txn_id}', 
                txn_id
            ))
        
        conn.commit()
        
        # Send callback if callback URL exists
        if txn['callback_url']:
            callback_data = {
                'txn_id': txn['txn_id'],
                'order_id': txn['order_id'],
                'merchant_id': txn['merchant_id'],
                'amount': float(txn['amount']),
                'status': new_status,
                'message': error_message,
                'payee_name': txn['payee_name'],
                'payee_mobile': txn['payee_mobile'],
                'payee_email': txn['payee_email'],
                'timestamp': datetime.now().isoformat()
            }
            
            try:
                print(f"[RECONCILIATION] Sending callback to: {txn['callback_url']}")
                response = requests.post(
                    txn['callback_url'],
                    json=callback_data,
                    headers={'Content-Type': 'application/json'},
                    timeout=60
                )
                
                # Log callback
                cursor.execute("""
                    INSERT INTO callback_logs 
                    (merchant_id, txn_id, callback_url, request_data, response_code, response_data, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, NOW())
                """, (
                    txn['merchant_id'],
                    txn_id,
                    txn['callback_url'],
                    json.dumps(callback_data),
                    response.status_code,
                    response.text[:1000]
                ))
                conn.commit()
                
                print(f"✅ Callback sent for payin {txn_id}: HTTP {response.status_code}")
            
            except requests.exceptions.Timeout:
                print(f"⚠️  Callback timeout for payin {txn_id} (60s)")
                
                # Log failed callback
                cursor.execute("""
                    INSERT INTO callback_logs 
                    (merchant_id, txn_id, callback_url, request_data, response_code, response_data, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, NOW())
                """, (
                    txn['merchant_id'],
                    txn_id,
                    txn['callback_url'],
                    json.dumps(callback_data),
                    0,
                    'Callback timeout after 60 seconds'
                ))
                conn.commit()
            
            except requests.exceptions.ConnectionError as e:
                print(f"⚠️  Callback connection error for payin {txn_id}: {str(e)}")
                
                # Log failed callback
                cursor.execute("""
                    INSERT INTO callback_logs 
                    (merchant_id, txn_id, callback_url, request_data, response_code, response_data, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, NOW())
                """, (
                    txn['merchant_id'],
                    txn_id,
                    txn['callback_url'],
                    json.dumps(callback_data),
                    0,
                    f'Connection error: {str(e)[:1000]}'
                ))
                conn.commit()
            
            except Exception as callback_error:
                print(f"⚠️  Callback failed for payin {txn_id}: {callback_error}")
                
                # Log failed callback
                cursor.execute("""
                    INSERT INTO callback_logs 
                    (merchant_id, txn_id, callback_url, request_data, response_code, response_data, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, NOW())
                """, (
                    txn['merchant_id'],
                    txn_id,
                    txn['callback_url'],
                    json.dumps(callback_data),
                    0,
                    str(callback_error)[:1000]
                ))
                conn.commit()
        
        return {
            'success': True, 
            'message': f'Payin status updated from {old_status} to {new_status} and callback sent',
            'old_status': old_status,
            'new_status': new_status
        }
    
    except Exception as e:
        conn.rollback()
        print(f"❌ Update payin status error: {e}")
        return {'success': False, 'message': str(e)}


def update_payout_status(cursor, conn, txn_id, new_status, reason):
    """
    Update payout transaction status and send callback
    Includes wallet refund for FAILED status
    """
    try:
        # Get transaction details
        cursor.execute("""
            SELECT 
                txn_id,
                order_id,
                reference_id,
                merchant_id,
                amount,
                charge_amount,
                net_amount,
                status,
                callback_url,
                bene_name,
                bene_mobile,
                bene_email,
                account_no,
                vpa
            FROM payout_transactions
            WHERE txn_id = %s
        """, (txn_id,))
        
        txn = cursor.fetchone()
        
        if not txn:
            return {'success': False, 'message': 'Transaction not found'}
        
        old_status = txn['status']
        
        # Check if status change is valid
        if old_status == new_status:
            return {'success': False, 'message': f'Transaction is already in {new_status} status'}
        
        # Update transaction status
        error_message = reason if reason else f'Status changed from {old_status} to {new_status} via manual reconciliation'
        
        if new_status == 'FAILED':
            cursor.execute("""
                UPDATE payout_transactions
                SET 
                    status = 'FAILED',
                    remarks = %s,
                    error_message = %s,
                    completed_at = NOW()
                WHERE txn_id = %s
            """, (reason, f'Manual reconciliation: {reason}', txn_id))
            
            # Refund to merchant wallet (settled balance) for FAILED payout
            cursor.execute("""
                UPDATE merchant_wallet
                SET settled_balance = settled_balance + %s
                WHERE merchant_id = %s
            """, (txn['amount'], txn['merchant_id']))
            
            # Log wallet transaction
            wallet_txn_id = f"MWT{datetime.now().strftime('%Y%m%d%H%M%S%f')[:17]}"
            cursor.execute("""
                SELECT settled_balance FROM merchant_wallet WHERE merchant_id = %s
            """, (txn['merchant_id'],))
            wallet_result = cursor.fetchone()
            balance_after = wallet_result['settled_balance'] if wallet_result else txn['amount']
            
            cursor.execute("""
                INSERT INTO merchant_wallet_transactions 
                (merchant_id, txn_id, txn_type, amount, balance_before, balance_after, description, reference_id)
                VALUES (%s, %s, 'PAYOUT_REFUND', %s, %s, %s, %s, %s)
            """, (
                txn['merchant_id'], 
                wallet_txn_id, 
                txn['amount'],
                balance_after - txn['amount'], 
                balance_after,
                f'Manual reconciliation payout refund - {txn_id}', 
                txn_id
            ))
        else:  # SUCCESS
            cursor.execute("""
                UPDATE payout_transactions
                SET 
                    status = 'SUCCESS',
                    remarks = %s,
                    completed_at = NOW()
                WHERE txn_id = %s
            """, (reason or 'Manual reconciliation - marked as success', txn_id))
        
        conn.commit()
        
        # Send callback if callback URL exists
        if txn['callback_url']:
            callback_data = {
                'txn_id': txn['txn_id'],
                'order_id': txn['order_id'],
                'reference_id': txn['reference_id'],
                'merchant_id': txn['merchant_id'],
                'amount': float(txn['amount']),
                'status': new_status,
                'message': error_message,
                'bene_name': txn['bene_name'],
                'bene_mobile': txn['bene_mobile'],
                'bene_email': txn['bene_email'],
                'account_no': txn['account_no'],
                'vpa': txn['vpa'],
                'timestamp': datetime.now().isoformat()
            }
            
            try:
                print(f"[RECONCILIATION] Sending callback to: {txn['callback_url']}")
                response = requests.post(
                    txn['callback_url'],
                    json=callback_data,
                    headers={'Content-Type': 'application/json'},
                    timeout=60
                )
                
                # Log callback
                cursor.execute("""
                    INSERT INTO callback_logs 
                    (merchant_id, txn_id, callback_url, request_data, response_code, response_data, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, NOW())
                """, (
                    txn['merchant_id'],
                    txn_id,
                    txn['callback_url'],
                    json.dumps(callback_data),
                    response.status_code,
                    response.text[:1000]
                ))
                conn.commit()
                
                print(f"✅ Callback sent for payout {txn_id}: HTTP {response.status_code}")
            
            except requests.exceptions.Timeout:
                print(f"⚠️  Callback timeout for payout {txn_id} (60s)")
                
                # Log failed callback
                cursor.execute("""
                    INSERT INTO callback_logs 
                    (merchant_id, txn_id, callback_url, request_data, response_code, response_data, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, NOW())
                """, (
                    txn['merchant_id'],
                    txn_id,
                    txn['callback_url'],
                    json.dumps(callback_data),
                    0,
                    'Callback timeout after 60 seconds'
                ))
                conn.commit()
            
            except requests.exceptions.ConnectionError as e:
                print(f"⚠️  Callback connection error for payout {txn_id}: {str(e)}")
                
                # Log failed callback
                cursor.execute("""
                    INSERT INTO callback_logs 
                    (merchant_id, txn_id, callback_url, request_data, response_code, response_data, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, NOW())
                """, (
                    txn['merchant_id'],
                    txn_id,
                    txn['callback_url'],
                    json.dumps(callback_data),
                    0,
                    f'Connection error: {str(e)[:1000]}'
                ))
                conn.commit()
            
            except Exception as callback_error:
                print(f"⚠️  Callback failed for payout {txn_id}: {callback_error}")
                
                # Log failed callback
                cursor.execute("""
                    INSERT INTO callback_logs 
                    (merchant_id, txn_id, callback_url, request_data, response_code, response_data, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, NOW())
                """, (
                    txn['merchant_id'],
                    txn_id,
                    txn['callback_url'],
                    json.dumps(callback_data),
                    0,
                    str(callback_error)[:1000]
                ))
                conn.commit()
        
        return {
            'success': True, 
            'message': f'Payout status updated from {old_status} to {new_status} and callback sent',
            'old_status': old_status,
            'new_status': new_status
        }
    
    except Exception as e:
        conn.rollback()
        print(f"❌ Update payout status error: {e}")
        return {'success': False, 'message': str(e)}


def process_failed_payin(cursor, conn, txn_id):
    """
    Process a single payin as FAILED and send callback
    """
    try:
        # Get transaction details
        cursor.execute("""
            SELECT 
                txn_id,
                order_id,
                merchant_id,
                amount,
                status,
                callback_url,
                payee_name,
                payee_mobile,
                payee_email
            FROM payin_transactions
            WHERE txn_id = %s
        """, (txn_id,))
        
        txn = cursor.fetchone()
        
        if not txn:
            return {'success': False, 'message': 'Transaction not found'}
        
        if txn['status'] != 'INITIATED':
            return {'success': False, 'message': f'Transaction status is {txn["status"]}, not INITIATED'}
        
        # Update transaction status to FAILED
        cursor.execute("""
            UPDATE payin_transactions
            SET 
                status = 'FAILED',
                error_message = 'PAYMENT NOT RECEIVED. QR EXPIRED AUTOMATICALLY.',
                completed_at = NOW()
            WHERE txn_id = %s
        """, (txn_id,))
        
        conn.commit()
        
        # Send callback if callback URL exists
        if txn['callback_url']:
            callback_data = {
                'txn_id': txn['txn_id'],
                'order_id': txn['order_id'],
                'merchant_id': txn['merchant_id'],
                'amount': float(txn['amount']),
                'status': 'FAILED',
                'message': 'PAYMENT NOT RECEIVED. QR EXPIRED AUTOMATICALLY.',
                'payee_name': txn['payee_name'],
                'payee_mobile': txn['payee_mobile'],
                'payee_email': txn['payee_email'],
                'timestamp': datetime.now().isoformat()
            }
            
            try:
                response = requests.post(
                    txn['callback_url'],
                    json=callback_data,
                    headers={'Content-Type': 'application/json'},
                    timeout=10
                )
                
                # Log callback
                cursor.execute("""
                    INSERT INTO callback_logs 
                    (merchant_id, txn_id, callback_url, request_data, response_code, response_data, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, NOW())
                """, (
                    txn['merchant_id'],
                    txn_id,
                    txn['callback_url'],
                    json.dumps(callback_data),
                    response.status_code,
                    response.text[:1000]
                ))
                conn.commit()
                
                print(f"✅ Callback sent for payin {txn_id}: {response.status_code}")
            
            except Exception as callback_error:
                print(f"⚠️  Callback failed for payin {txn_id}: {callback_error}")
                
                # Log failed callback
                cursor.execute("""
                    INSERT INTO callback_logs 
                    (merchant_id, txn_id, callback_url, request_data, response_code, response_data, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, NOW())
                """, (
                    txn['merchant_id'],
                    txn_id,
                    txn['callback_url'],
                    json.dumps(callback_data),
                    0,
                    str(callback_error)[:1000]
                ))
                conn.commit()
        
        return {'success': True, 'message': 'Payin marked as FAILED and callback sent'}
    
    except Exception as e:
        conn.rollback()
        print(f"❌ Process failed payin error: {e}")
        return {'success': False, 'message': str(e)}


def process_failed_payout(cursor, conn, txn_id):
    """
    Process a single payout as FAILED and send callback
    """
    try:
        # Get transaction details
        cursor.execute("""
            SELECT 
                txn_id,
                order_id,
                reference_id,
                merchant_id,
                amount,
                status,
                callback_url,
                bene_name,
                bene_mobile,
                bene_email,
                account_no,
                vpa
            FROM payout_transactions
            WHERE txn_id = %s
        """, (txn_id,))
        
        txn = cursor.fetchone()
        
        if not txn:
            return {'success': False, 'message': 'Transaction not found'}
        
        if txn['status'] not in ['QUEUED', 'INITIATED']:
            return {'success': False, 'message': f'Transaction status is {txn["status"]}, not QUEUED or INITIATED'}
        
        # Update transaction status to FAILED
        cursor.execute("""
            UPDATE payout_transactions
            SET 
                status = 'FAILED',
                error_message = 'PAYOUT FAILED. TRANSACTION COULD NOT BE PROCESSED.',
                completed_at = NOW()
            WHERE txn_id = %s
        """, (txn_id,))
        
        conn.commit()
        
        # Send callback if callback URL exists
        if txn['callback_url']:
            callback_data = {
                'txn_id': txn['txn_id'],
                'order_id': txn['order_id'],
                'reference_id': txn['reference_id'],
                'merchant_id': txn['merchant_id'],
                'amount': float(txn['amount']),
                'status': 'FAILED',
                'message': 'PAYOUT FAILED. TRANSACTION COULD NOT BE PROCESSED.',
                'bene_name': txn['bene_name'],
                'bene_mobile': txn['bene_mobile'],
                'bene_email': txn['bene_email'],
                'account_no': txn['account_no'],
                'vpa': txn['vpa'],
                'timestamp': datetime.now().isoformat()
            }
            
            try:
                response = requests.post(
                    txn['callback_url'],
                    json=callback_data,
                    headers={'Content-Type': 'application/json'},
                    timeout=10
                )
                
                # Log callback
                cursor.execute("""
                    INSERT INTO callback_logs 
                    (merchant_id, txn_id, callback_url, request_data, response_code, response_data, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, NOW())
                """, (
                    txn['merchant_id'],
                    txn_id,
                    txn['callback_url'],
                    json.dumps(callback_data),
                    response.status_code,
                    response.text[:1000]
                ))
                conn.commit()
                
                print(f"✅ Callback sent for payout {txn_id}: {response.status_code}")
            
            except Exception as callback_error:
                print(f"⚠️  Callback failed for payout {txn_id}: {callback_error}")
                
                # Log failed callback
                cursor.execute("""
                    INSERT INTO callback_logs 
                    (merchant_id, txn_id, callback_url, request_data, response_code, response_data, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, NOW())
                """, (
                    txn['merchant_id'],
                    txn_id,
                    txn['callback_url'],
                    json.dumps(callback_data),
                    0,
                    str(callback_error)[:1000]
                ))
                conn.commit()
        
        return {'success': True, 'message': 'Payout marked as FAILED and callback sent'}
    
    except Exception as e:
        conn.rollback()
        print(f"❌ Process failed payout error: {e}")
        return {'success': False, 'message': str(e)}
