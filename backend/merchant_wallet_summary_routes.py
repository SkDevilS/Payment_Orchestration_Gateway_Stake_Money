"""
Merchant Wallet Summary Routes
API endpoints for admin to view detailed merchant wallet summary with payin/payout breakdown
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import get_db_connection

merchant_wallet_summary_bp = Blueprint('merchant_wallet_summary', __name__, url_prefix='/api/admin/merchant-wallet-summary')


@merchant_wallet_summary_bp.route('/<merchant_id>', methods=['GET'])
@jwt_required()
def get_merchant_wallet_summary(merchant_id):
    """
    Get comprehensive wallet summary for a specific merchant
    Includes:
    - Total payin (with/without charges)
    - Total payout (with/without charges)
    - Settled and unsettled wallet balances
    - Date filtering support
    """
    try:
        admin_id = get_jwt_identity()
        
        # Get date filters from query params
        from_date = request.args.get('from_date')
        to_date = request.args.get('to_date')
        
        conn = get_db_connection()
        if not conn:
            return jsonify({
                'success': False,
                'message': 'Database connection failed'
            }), 500
        
        with conn.cursor() as cursor:
            # Get merchant wallet balances (settled and unsettled)
            cursor.execute("""
                SELECT 
                    settled_balance,
                    unsettled_balance,
                    balance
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
                settled_balance = 0.00
                unsettled_balance = 0.00
            
            # Build payin query with date filters
            payin_query = """
                SELECT 
                    COALESCE(SUM(amount), 0) as total_payin_without_charges,
                    COALESCE(SUM(charge_amount), 0) as total_payin_charges,
                    COALESCE(SUM(net_amount), 0) as total_payin_with_charges,
                    COUNT(*) as payin_count
                FROM payin_transactions
                WHERE merchant_id = %s AND status = 'SUCCESS'
            """
            
            payin_params = [merchant_id]
            
            if from_date:
                payin_query += " AND DATE(created_at) >= %s"
                payin_params.append(from_date)
            
            if to_date:
                payin_query += " AND DATE(created_at) <= %s"
                payin_params.append(to_date)
            
            cursor.execute(payin_query, payin_params)
            payin_result = cursor.fetchone()
            
            total_payin_without_charges = float(payin_result['total_payin_without_charges']) if payin_result else 0.00
            total_payin_charges = float(payin_result['total_payin_charges']) if payin_result else 0.00
            total_payin_with_charges = float(payin_result['total_payin_with_charges']) if payin_result else 0.00
            payin_count = int(payin_result['payin_count']) if payin_result else 0
            
            # Build payout query with date filters
            payout_query = """
                SELECT 
                    COALESCE(SUM(amount), 0) as total_payout_without_charges,
                    COALESCE(SUM(charge_amount), 0) as total_payout_charges,
                    COALESCE(SUM(net_amount), 0) as total_payout_with_charges,
                    COUNT(*) as payout_count
                FROM payout_transactions
                WHERE merchant_id = %s AND status IN ('SUCCESS', 'QUEUED', 'INITIATED', 'INPROCESS')
            """
            
            payout_params = [merchant_id]
            
            if from_date:
                payout_query += " AND DATE(created_at) >= %s"
                payout_params.append(from_date)
            
            if to_date:
                payout_query += " AND DATE(created_at) <= %s"
                payout_params.append(to_date)
            
            cursor.execute(payout_query, payout_params)
            payout_result = cursor.fetchone()
            
            total_payout_without_charges = float(payout_result['total_payout_without_charges']) if payout_result else 0.00
            total_payout_charges = float(payout_result['total_payout_charges']) if payout_result else 0.00
            total_payout_with_charges = float(payout_result['total_payout_with_charges']) if payout_result else 0.00
            payout_count = int(payout_result['payout_count']) if payout_result else 0
            
            # Get merchant details
            cursor.execute("""
                SELECT full_name, email, mobile
                FROM merchants
                WHERE merchant_id = %s
            """, (merchant_id,))
            
            merchant_result = cursor.fetchone()
            merchant_name = merchant_result['full_name'] if merchant_result else merchant_id
            merchant_email = merchant_result['email'] if merchant_result else ''
            merchant_mobile = merchant_result['mobile'] if merchant_result else ''
        
        conn.close()
        
        return jsonify({
            'success': True,
            'data': {
                'merchant_id': merchant_id,
                'merchant_name': merchant_name,
                'merchant_email': merchant_email,
                'merchant_mobile': merchant_mobile,
                'settled_balance': settled_balance,
                'unsettled_balance': unsettled_balance,
                'payin': {
                    'total_with_charges': total_payin_with_charges,
                    'total_charges': total_payin_charges,
                    'total_without_charges': total_payin_without_charges,
                    'count': payin_count
                },
                'payout': {
                    'total_with_charges': total_payout_with_charges,
                    'total_charges': total_payout_charges,
                    'total_without_charges': total_payout_without_charges,
                    'count': payout_count
                },
                'date_filter': {
                    'from_date': from_date,
                    'to_date': to_date
                }
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500
