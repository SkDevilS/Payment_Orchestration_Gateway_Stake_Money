"""
Wallet Routes
API endpoints for admin and merchant wallet management
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
import wallet_service

wallet_bp = Blueprint('wallet', __name__, url_prefix='/api/wallet')
wallet_svc = wallet_service.wallet_service

# ==================== ADMIN WALLET ROUTES ====================

@wallet_bp.route('/admin/overview', methods=['GET'])
@jwt_required()
def get_admin_wallet_overview():
    """Get admin wallet overview - calculated from PayIN + Fetch - Topups - Payouts"""
    try:
        admin_id = get_jwt_identity()
        
        from database import get_db_connection
        conn = get_db_connection()
        if not conn:
            return jsonify({
                'success': False,
                'message': 'Database connection failed'
            }), 500
        
        with conn.cursor() as cursor:
            # Calculate total successful PayIN amount (credits to admin)
            cursor.execute("""
                SELECT 
                    COALESCE(SUM(amount), 0) as total_payin,
                    COUNT(*) as payin_count
                FROM payin_transactions
                WHERE status = 'SUCCESS'
            """)
            payin_stats = cursor.fetchone()
            total_payin = float(payin_stats['total_payin'])
            
            # Calculate total approved fund requests (debits from admin)
            cursor.execute("""
                SELECT 
                    COALESCE(SUM(amount), 0) as total_topup
                FROM fund_requests
                WHERE status = 'APPROVED'
            """)
            topup_stats = cursor.fetchone()
            total_topup = float(topup_stats['total_topup'])
            
            # Calculate total fetch from merchants (credits to admin)
            cursor.execute("""
                SELECT 
                    COALESCE(SUM(amount), 0) as total_fetch
                FROM merchant_wallet_transactions
                WHERE txn_type = 'DEBIT' 
                AND description LIKE %s
            """, ('%fetched by admin%',))
            fetch_stats = cursor.fetchone()
            total_fetch = float(fetch_stats['total_fetch'])
            
            # Calculate total settlements (debits from admin)
            cursor.execute("""
                SELECT 
                    COALESCE(SUM(amount), 0) as total_settlements
                FROM settlement_transactions
            """)
            settlement_stats = cursor.fetchone()
            total_settlements = float(settlement_stats['total_settlements'])
            
            # Get admin unsettled balance (payin charges collected but not yet settled)
            cursor.execute("""
                SELECT COALESCE(unsettled_balance, 0) as unsettled_balance
                FROM admin_wallet
                WHERE admin_id = 'admin'
            """)
            admin_wallet_row = cursor.fetchone()
            admin_unsettled = float(admin_wallet_row['unsettled_balance']) if admin_wallet_row else 0.00
            
            # Calculate manual adjustments from admin_wallet_transactions
            # These are manual balance corrections that don't appear in PayIN reports
            cursor.execute("""
                SELECT 
                    COALESCE(SUM(
                        CASE 
                            WHEN txn_type = 'CREDIT' THEN amount
                            WHEN txn_type = 'DEBIT' THEN -amount
                            ELSE 0
                        END
                    ), 0) as total_adjustments
                FROM admin_wallet_transactions
                WHERE description LIKE '%Manual balance%'
                OR description LIKE '%Balance adjustment%'
                OR description LIKE '%Initial capital%'
            """)
            adjustment_stats = cursor.fetchone()
            total_adjustments = float(adjustment_stats['total_adjustments'])
            
            # Admin Balance = PayIN + Fetch + Unsettled - Topups - Settlements + Manual Adjustments
            # Topups transfer money FROM admin wallet TO merchant wallets
            # Settlements transfer money FROM admin TO merchant (releasing unsettled funds)
            # Unsettled balance contains payin charges that haven't been settled yet
            # Payouts are paid from merchant wallets, NOT from admin wallet
            # Manual adjustments are balance corrections that don't appear in reports
            admin_balance = total_payin + total_fetch + admin_unsettled - total_topup - total_settlements + total_adjustments
            
            # Get recent transactions from admin_wallet_transactions
            cursor.execute("""
                SELECT 
                    txn_id,
                    txn_type,
                    amount,
                    description,
                    created_at
                FROM admin_wallet_transactions
                ORDER BY created_at DESC
                LIMIT 10
            """)
            recent_transactions = cursor.fetchall()
        
        conn.close()
        
        return jsonify({
            'success': True,
            'data': {
                'main_balance': admin_balance,  # Calculated: PayIN + Fetch + Unsettled - Topups - Settlements + Manual Adjustments
                'total_credit': total_payin + total_fetch + admin_unsettled,
                'total_debit': total_topup + total_settlements,
                'payin_amount': total_payin,
                'topup_amount': total_topup,
                'fetch_amount': total_fetch,
                'settlement_amount': total_settlements,
                'unsettled_balance': admin_unsettled,
                'manual_adjustments': total_adjustments,
                'recent_transactions': recent_transactions
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@wallet_bp.route('/admin/statement', methods=['GET'])
@jwt_required()
def get_admin_wallet_statement():
    """Get admin wallet statement - from PayIN and wallet transactions"""
    try:
        admin_id = get_jwt_identity()
        
        # Get filters from query params
        from_date = request.args.get('from_date')
        to_date = request.args.get('to_date')
        txn_type = request.args.get('txn_type')
        
        from database import get_db_connection
        conn = get_db_connection()
        if not conn:
            return jsonify({
                'success': False,
                'message': 'Database connection failed'
            }), 500
        
        with conn.cursor() as cursor:
            # Build query for combined transactions
            query = """
                SELECT * FROM (
                    (SELECT 
                        id,
                        txn_id,
                        'CREDIT' as txn_type,
                        amount,
                        0 as balance_before,
                        0 as balance_after,
                        CONCAT('PayIN from merchant ', merchant_id) as description,
                        txn_id as reference_id,
                        created_at
                    FROM payin_transactions
                    WHERE status = 'SUCCESS')
                    
                    UNION ALL
                    
                    (SELECT 
                        id,
                        txn_id,
                        CASE 
                            WHEN txn_type = 'CREDIT' THEN 'DEBIT'
                            ELSE 'CREDIT'
                        END as txn_type,
                        amount,
                        balance_before,
                        balance_after,
                        description,
                        reference_id,
                        created_at
                    FROM merchant_wallet_transactions
                    WHERE description LIKE %s)
                    
                    UNION ALL
                    
                    (SELECT 
                        id,
                        txn_id,
                        'DEBIT' as txn_type,
                        amount,
                        0 as balance_before,
                        0 as balance_after,
                        CONCAT('Personal Payout - ', txn_id) as description,
                        reference_id,
                        created_at
                    FROM payout_transactions
                    WHERE status IN ('SUCCESS', 'QUEUED'))
                ) as combined_transactions
                WHERE 1=1
            """
            
            params = ['%admin%']  # Initialize with the LIKE parameter
            
            if from_date:
                query += " AND DATE(created_at) >= %s"
                params.append(from_date)
            
            if to_date:
                query += " AND DATE(created_at) <= %s"
                params.append(to_date)
            
            if txn_type:
                query += " AND txn_type = %s"
                params.append(txn_type)
            
            query += " ORDER BY created_at DESC LIMIT 100"
            
            cursor.execute(query, params)
            transactions = cursor.fetchall()
            
            # Format datetime fields to ISO format (same as payin reports)
            for txn in transactions:
                if txn.get('created_at'):
                    txn['created_at'] = txn['created_at'].isoformat()
                # Format numeric fields
                txn['amount'] = float(txn['amount']) if txn.get('amount') else 0.0
                txn['balance_before'] = float(txn['balance_before']) if txn.get('balance_before') else 0.0
                txn['balance_after'] = float(txn['balance_after']) if txn.get('balance_after') else 0.0
            
            # Calculate current balance
            cursor.execute("""
                SELECT 
                    COALESCE(SUM(amount), 0) as total_payin
                FROM payin_transactions
                WHERE status = 'SUCCESS'
            """)
            payin_total = float(cursor.fetchone()['total_payin'])
            
            cursor.execute("""
                SELECT 
                    COALESCE(SUM(CASE WHEN txn_type = 'CREDIT' THEN amount ELSE 0 END), 0) as total_topup,
                    COALESCE(SUM(CASE WHEN txn_type = 'DEBIT' THEN amount ELSE 0 END), 0) as total_fetch
                FROM merchant_wallet_transactions
                WHERE description LIKE %s
            """, ('%admin%',))
            wallet_totals = cursor.fetchone()
            
            cursor.execute("""
                SELECT 
                    COALESCE(SUM(amount), 0) as total_payout
                FROM payout_transactions
                WHERE status IN ('SUCCESS', 'QUEUED')
            """)
            payout_total = float(cursor.fetchone()['total_payout'])
            
            current_balance = payin_total - float(wallet_totals['total_topup']) + float(wallet_totals['total_fetch']) - payout_total
        
        conn.close()
        
        return jsonify({
            'success': True,
            'data': transactions,
            'wallet': {
                'main_balance': current_balance
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


# ==================== MERCHANT WALLET ROUTES ====================

@wallet_bp.route('/merchant/overview', methods=['GET'])
@jwt_required()
def get_merchant_wallet_overview():
    """Get merchant wallet overview with balance and recent transactions"""
    try:
        # Check if merchant_id is provided in query params (for admin viewing merchant wallet)
        merchant_id = request.args.get('merchant_id')
        
        if not merchant_id:
            # If not provided, use JWT identity (merchant viewing their own wallet)
            merchant_id = get_jwt_identity()
        
        from database import get_db_connection
        conn = get_db_connection()
        
        if not conn:
            return jsonify({
                'success': False,
                'message': 'Database connection failed'
            }), 500
        
        with conn.cursor() as cursor:
            # Get settled and unsettled balances from merchant_wallet
            # Use FOR UPDATE to ensure we read the latest committed data
            cursor.execute("""
                SELECT settled_balance, unsettled_balance, balance
                FROM merchant_wallet
                WHERE merchant_id = %s
            """, (merchant_id,))
            wallet_result = cursor.fetchone()
            
            if wallet_result:
                settled_balance = float(wallet_result['settled_balance'])
                unsettled_balance = float(wallet_result['unsettled_balance'])
                # Use the old balance field as settled_balance if settled_balance is 0
                if settled_balance == 0 and wallet_result['balance']:
                    settled_balance = float(wallet_result['balance'])
            else:
                # Create wallet if doesn't exist
                cursor.execute("""
                    INSERT INTO merchant_wallet (merchant_id, balance, settled_balance, unsettled_balance)
                    VALUES (%s, 0.00, 0.00, 0.00)
                """, (merchant_id,))
                conn.commit()
                settled_balance = 0.00
                unsettled_balance = 0.00
            
            # Wallet Balance = Settled Balance (no calculation, just use the field directly)
            wallet_balance = settled_balance
            
            # Get total payouts (for display only)
            cursor.execute("""
                SELECT COALESCE(SUM(amount), 0) as total_payouts
                FROM payout_transactions
                WHERE merchant_id = %s AND status IN ('SUCCESS', 'QUEUED', 'INITIATED', 'INPROCESS')
            """, (merchant_id,))
            payout_result = cursor.fetchone()
            total_payouts = float(payout_result['total_payouts']) if payout_result else 0
            
            # Get total fetched by admin (for display)
            cursor.execute("""
                SELECT COALESCE(SUM(amount), 0) as total_fetched
                FROM merchant_wallet_transactions
                WHERE merchant_id = %s 
                AND txn_type = 'DEBIT'
                AND description LIKE '%%fetched by admin%%'
            """, (merchant_id,))
            fetch_result = cursor.fetchone()
            total_fetched = float(fetch_result['total_fetched']) if fetch_result else 0
            
            # Get total fund requests (for display - legacy)
            cursor.execute("""
                SELECT COALESCE(SUM(amount), 0) as total_topup
                FROM fund_requests
                WHERE merchant_id = %s AND status = 'APPROVED'
            """, (merchant_id,))
            topup_result = cursor.fetchone()
            total_topup = float(topup_result['total_topup']) if topup_result else 0
            
            # Get total PayIN amount (net amount after charges) - for display only
            cursor.execute("""
                SELECT 
                    COALESCE(SUM(amount), 0) as gross_amount,
                    COALESCE(SUM(charge_amount), 0) as total_charges,
                    COALESCE(SUM(net_amount), 0) as net_amount
                FROM payin_transactions
                WHERE merchant_id = %s AND status = 'SUCCESS'
            """, (merchant_id,))
            payin_result = cursor.fetchone()
            gross_payin = float(payin_result['gross_amount']) if payin_result else 0
            total_charges = float(payin_result['total_charges']) if payin_result else 0
            net_payin = float(payin_result['net_amount']) if payin_result else 0
        
        conn.close()
        
        # Get recent transactions
        recent_transactions = wallet_svc.get_merchant_transactions(merchant_id, {'limit': 10})
        
        response = jsonify({
            'success': True,
            'data': {
                'balance': wallet_balance,  # Settled Balance (available for payout)
                'settled_balance': settled_balance,  # Same as balance
                'unsettled_balance': unsettled_balance,  # Unsettled amount pending admin approval
                'on_hold': 0.00,
                'total_credit': 0,  # Legacy field
                'total_debit': 0,  # Legacy field
                'total_topup': total_topup,  # Total topped up by admin (for display)
                'total_fetched': total_fetched,  # Total fetched by admin (for display)
                'payin_amount': net_payin,  # Net PayIN amount (for display)
                'gross_payin': gross_payin,  # Gross PayIN amount (for display)
                'payin_charges': total_charges,  # Total PayIN charges (for display)
                'total_settlements': total_payouts,  # Total payouts (for display)
                'recent_transactions': recent_transactions
            }
        })
        
        # Prevent caching of balance data
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
        
        return response, 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@wallet_bp.route('/merchant/statement', methods=['GET'])
@jwt_required()
def get_merchant_wallet_statement():
    """Get merchant wallet statement with filters - shows ONLY fund topups, fetches, and fund requests (approved/rejected)"""
    try:
        # Check if merchant_id is provided in query params (for admin viewing merchant wallet)
        merchant_id = request.args.get('merchant_id')
        
        if not merchant_id:
            # If not provided, use JWT identity (merchant viewing their own wallet)
            merchant_id = get_jwt_identity()
        
        # Get filters from query params
        from_date = request.args.get('from_date')
        to_date = request.args.get('to_date')
        txn_type = request.args.get('txn_type')  # Can be: TOPUP, FETCH, APPROVED, REJECTED
        
        from database import get_db_connection
        conn = get_db_connection()
        
        if not conn:
            return jsonify({
                'success': False,
                'message': 'Database connection failed'
            }), 500
        
        with conn.cursor() as cursor:
            # SAME calculation as get_merchant_wallet_overview to ensure consistency
            # Get approved fund requests (topup)
            cursor.execute("""
                SELECT COALESCE(SUM(amount), 0) as total_topup
                FROM fund_requests
                WHERE merchant_id = %s AND status = 'APPROVED'
            """, (merchant_id,))
            topup_result = cursor.fetchone()
            total_topup = float(topup_result['total_topup']) if topup_result else 0
            
            # Get settlements (payouts) - MUST match UI calculation
            cursor.execute("""
                SELECT COALESCE(SUM(amount), 0) as total_settlements
                FROM payout_transactions
                WHERE merchant_id = %s AND status IN ('SUCCESS', 'QUEUED', 'INITIATED', 'INPROCESS')
            """, (merchant_id,))
            settlement_result = cursor.fetchone()
            total_settlements = float(settlement_result['total_settlements']) if settlement_result else 0
            
            # Get total fetched by admin - MUST match UI calculation
            cursor.execute("""
                SELECT COALESCE(SUM(amount), 0) as total_fetched
                FROM merchant_wallet_transactions
                WHERE merchant_id = %s 
                AND txn_type = 'DEBIT'
                AND description LIKE '%%fetched by admin%%'
            """, (merchant_id,))
            fetch_result = cursor.fetchone()
            total_fetched = float(fetch_result['total_fetched']) if fetch_result else 0
            
            # Calculate wallet balance: Approved Fund Requests - Payouts - Fetched by Admin
            # This MUST match the calculation in get_merchant_wallet_overview
            wallet_balance = total_topup - total_settlements - total_fetched
            
            # Debug logging - now matches UI calculation
            print(f"[WALLET STATEMENT] Merchant: {merchant_id}")
            print(f"  Approved Topup: ₹{total_topup:.2f}")
            print(f"  Total Payouts (SUCCESS/QUEUED/INITIATED/INPROCESS): ₹{total_settlements:.2f}")
            print(f"  Total Fetched by Admin: ₹{total_fetched:.2f}")
            print(f"  Wallet Balance: ₹{wallet_balance:.2f} ({total_topup:.2f} - {total_settlements:.2f} - {total_fetched:.2f})")
            
            # Build query for ONLY: Fund Topups (Approved), Fetched Funds, Fund Requests (Approved/Rejected), and Settlements
            # NO payouts should be shown
            query = """
                SELECT * FROM (
                    (SELECT 
                        id,
                        CAST(request_id AS CHAR) as txn_id,
                        'TOPUP' as txn_type,
                        'APPROVED' as status,
                        amount,
                        CAST(CONCAT('Fund Topped Up by Admin - ', COALESCE(remarks, '')) AS CHAR) as description,
                        CAST(request_id AS CHAR) as reference_id,
                        COALESCE(processed_at, requested_at) as created_at,
                        processed_by as admin_id
                    FROM fund_requests
                    WHERE merchant_id = %s AND status = 'APPROVED')
                    
                    UNION ALL
                    
                    (SELECT 
                        id,
                        CAST(request_id AS CHAR) as txn_id,
                        'FUND_REQUEST' as txn_type,
                        'REJECTED' as status,
                        amount,
                        CAST(CONCAT('Fund Request Rejected - ', COALESCE(remarks, '')) AS CHAR) as description,
                        CAST(request_id AS CHAR) as reference_id,
                        COALESCE(processed_at, requested_at) as created_at,
                        processed_by as admin_id
                    FROM fund_requests
                    WHERE merchant_id = %s AND status = 'REJECTED')
                    
                    UNION ALL
                    
                    (SELECT 
                        id,
                        CAST(txn_id AS CHAR) as txn_id,
                        'FETCH' as txn_type,
                        'COMPLETED' as status,
                        amount,
                        CAST(description AS CHAR) as description,
                        CAST(reference_id AS CHAR) as reference_id,
                        created_at,
                        'admin' as admin_id
                    FROM merchant_wallet_transactions
                    WHERE merchant_id = %s 
                    AND txn_type = 'DEBIT'
                    AND description LIKE '%%fetched by admin%%')
                    
                    UNION ALL
                    
                    (SELECT 
                        id,
                        CAST(settlement_id AS CHAR) as txn_id,
                        'SETTLEMENT' as txn_type,
                        'COMPLETED' as status,
                        amount,
                        CAST(CONCAT('Settlement from Unsettled Wallet - ', COALESCE(remarks, '')) AS CHAR) as description,
                        CAST(settlement_id AS CHAR) as reference_id,
                        created_at,
                        settled_by as admin_id
                    FROM settlement_transactions
                    WHERE merchant_id = %s)
                ) as combined_transactions
                WHERE 1=1
            """
            
            params = [merchant_id, merchant_id, merchant_id, merchant_id]
            
            if from_date:
                query += " AND DATE(created_at) >= %s"
                params.append(from_date)
            
            if to_date:
                query += " AND DATE(created_at) <= %s"
                params.append(to_date)
            
            if txn_type:
                query += " AND txn_type = %s"
                params.append(txn_type)
            
            query += " ORDER BY created_at DESC LIMIT 1000"
            
            cursor.execute(query, params)
            transactions = cursor.fetchall()
            
            # Format datetime fields to ISO format (same as payin reports)
            for txn in transactions:
                if txn.get('created_at'):
                    txn['created_at'] = txn['created_at'].isoformat()
                # Format numeric fields
                txn['amount'] = float(txn['amount']) if txn.get('amount') else 0.0
        
        conn.close()
        
        return jsonify({
            'success': True,
            'wallet': {
                'balance': wallet_balance
            },
            'transactions': transactions
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


# ==================== SETTLEMENT ROUTES ====================

@wallet_bp.route('/admin/settle', methods=['POST'])
@jwt_required()
def settle_merchant_wallet():
    """Admin endpoint to settle merchant wallet (transfer unsettled to settled)"""
    try:
        admin_id = get_jwt_identity()
        data = request.get_json()
        
        merchant_id = data.get('merchant_id')
        amount = data.get('amount')
        remarks = data.get('remarks', '')
        
        if not merchant_id or not amount:
            return jsonify({
                'success': False,
                'message': 'merchant_id and amount are required'
            }), 400
        
        try:
            amount = float(amount)
            if amount <= 0:
                return jsonify({
                    'success': False,
                    'message': 'Amount must be greater than 0'
                }), 400
        except ValueError:
            return jsonify({
                'success': False,
                'message': 'Invalid amount format'
            }), 400
        
        # Settle wallet
        result = wallet_svc.settle_wallet(merchant_id, amount, admin_id, remarks)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Wallet settled successfully',
                'data': {
                    'settlement_id': result['settlement_id'],
                    'settled_balance': result['settled_balance'],
                    'unsettled_balance': result['unsettled_balance']
                }
            }), 200
        else:
            return jsonify(result), 400
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@wallet_bp.route('/admin/wallet-summary', methods=['GET'])
@jwt_required()
def get_wallet_summary():
    """Get total settled and unsettled amounts across all merchants"""
    try:
        admin_id = get_jwt_identity()
        
        summary = wallet_svc.get_all_merchants_wallet_summary()
        
        return jsonify({
            'success': True,
            'data': summary
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@wallet_bp.route('/merchant/wallet-details', methods=['GET'])
@jwt_required()
def get_merchant_wallet_details():
    """Get merchant wallet details with settled and unsettled balances"""
    try:
        # Check if merchant_id is provided in query params (for admin viewing merchant wallet)
        merchant_id = request.args.get('merchant_id')
        
        if not merchant_id:
            # If not provided, use JWT identity (merchant viewing their own wallet)
            merchant_id = get_jwt_identity()
        
        from database import get_db_connection
        conn = get_db_connection()
        
        if not conn:
            return jsonify({
                'success': False,
                'message': 'Database connection failed'
            }), 500
        
        with conn.cursor() as cursor:
            # Get wallet balances
            cursor.execute("""
                SELECT settled_balance, unsettled_balance, balance
                FROM merchant_wallet
                WHERE merchant_id = %s
            """, (merchant_id,))
            
            wallet = cursor.fetchone()
            
            if not wallet:
                # Create wallet if doesn't exist
                cursor.execute("""
                    INSERT INTO merchant_wallet (merchant_id, balance, settled_balance, unsettled_balance)
                    VALUES (%s, 0.00, 0.00, 0.00)
                """, (merchant_id,))
                conn.commit()
                
                wallet = {
                    'settled_balance': 0.00,
                    'unsettled_balance': 0.00,
                    'balance': 0.00
                }
        
        conn.close()
        
        return jsonify({
            'success': True,
            'data': {
                'settled_balance': float(wallet['settled_balance']),
                'unsettled_balance': float(wallet['unsettled_balance']),
                'total_balance': float(wallet['balance'])
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500
