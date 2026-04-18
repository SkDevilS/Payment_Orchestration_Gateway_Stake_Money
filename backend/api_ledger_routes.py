"""
API Ledger Routes - Admin API transaction analytics
Provides comprehensive API-wise transaction statistics for payin and payout
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import get_db_connection

api_ledger_bp = Blueprint('api_ledger', __name__, url_prefix='/api/api-ledger')


@api_ledger_bp.route('/apis', methods=['GET'])
@jwt_required()
def get_apis():
    """Get list of APIs from service routing - returns original pg_partner names"""
    try:
        service_type = request.args.get('service_type', 'PAYIN')
        
        conn = get_db_connection()
        if not conn:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = conn.cursor()
        
        # Get unique PG partners for the service type
        cursor.execute("""
            SELECT DISTINCT pg_partner
            FROM service_routing
            WHERE service_type = %s
            ORDER BY pg_partner
        """, (service_type,))
        
        apis = cursor.fetchall()
        cursor.close()
        conn.close()
        
        # Build API list with display name mapping
        api_list = []
        seen_apis = set()
        
        for api in apis:
            pg_partner = api['pg_partner']
            pg_lower = pg_partner.lower()
            
            # Skip excluded APIs
            if service_type == 'PAYIN':
                # Exclude Airpay from PAYIN (old integration)
                if pg_lower in ['airpay']:
                    continue
                # Map Mudrape for display
                if pg_lower == 'mudrape':
                    if 'mudrape' not in seen_apis:
                        api_list.append({'id': pg_partner, 'name': 'Mudrape'})
                        seen_apis.add('mudrape')
                    continue
                # Map Viyonapay to Viyonapay_Grosmart for display
                if pg_lower == 'viyonapay':
                    if 'viyonapay' not in seen_apis:
                        api_list.append({'id': pg_partner, 'name': 'Viyonapay_Grosmart'})
                        seen_apis.add('viyonapay')
                    continue
                
                # Map Viyonapay_Jaharvir for display
                if pg_lower == 'viyonapay_jaharvir':
                    if 'viyonapay_jaharvir' not in seen_apis:
                        api_list.append({'id': pg_partner, 'name': 'Viyonapay_Jaharvir'})
                        seen_apis.add('viyonapay_jaharvir')
                    continue
                # Map Airpay_Truaxis for display
                if pg_lower == 'airpay_truaxis':
                    if 'airpay_truaxis' not in seen_apis:
                        api_list.append({'id': pg_partner, 'name': 'Airpay_Truaxis'})
                        seen_apis.add('airpay_truaxis')
                    continue
            else:  # PAYOUT
                # Exclude Mudrape and Paytouch from PAYOUT
                if pg_lower in ['mudrape', 'paytouch']:
                    continue
                # Map Paytouch2 to Paytouch2_Truaxis for display
                if pg_lower == 'paytouch2':
                    if 'paytouch2' not in seen_apis:
                        api_list.append({'id': pg_partner, 'name': 'Paytouch2_Truaxis'})
                        seen_apis.add('paytouch2')
                    continue
            
            # Add other APIs with original name
            if pg_lower not in seen_apis:
                api_list.append({'id': pg_partner, 'name': pg_partner})
                seen_apis.add(pg_lower)
        
        return jsonify({'success': True, 'apis': api_list}), 200
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': str(e)}), 500


@api_ledger_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_api_stats():
    """Get transaction statistics for a specific API"""
    try:
        api_name = request.args.get('api_name')
        service_type = request.args.get('service_type', 'PAYIN')
        period = request.args.get('period', 'today')
        from_date = request.args.get('from_date')
        to_date = request.args.get('to_date')
        
        if not api_name:
            return jsonify({'success': False, 'message': 'API name required'}), 400
        
        conn = get_db_connection()
        if not conn:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = conn.cursor()
        
        # Determine date condition
        if from_date and to_date:
            date_condition = "DATE(created_at) BETWEEN %s AND %s"
            date_params = [from_date, to_date]
        elif period == 'today':
            date_condition = "DATE(created_at) = CURDATE()"
            date_params = []
        elif period == 'yesterday':
            date_condition = "DATE(created_at) = DATE_SUB(CURDATE(), INTERVAL 1 DAY)"
            date_params = []
        elif period == 'last_7_days':
            date_condition = "DATE(created_at) >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)"
            date_params = []
        elif period == 'last_30_days':
            date_condition = "DATE(created_at) >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)"
            date_params = []
        else:
            date_condition = "DATE(created_at) = CURDATE()"
            date_params = []
        
        # Get statistics
        if service_type == 'PAYIN':
            table = 'payin_transactions'
            # For payin: net amount is what merchant receives (amount - charges)
            net_formula = 'amount - COALESCE(charge_amount, 0)'
        else:
            table = 'payout_transactions'
            # For payout: net amount is what's deducted from wallet (amount + charges)
            net_formula = 'amount + COALESCE(charge_amount, 0)'
        
        # Map display names back to database pg_partner names
        # Frontend sends display names, we need to use database names for queries
        api_name_map = {
            'mudrape': 'Mudrape',
            'viyonapay_grosmart': 'Viyonapay',  # or 'VIYONAPAY' depending on what's in DB
            'viyonapay_jaharvir': 'VIYONAPAY_JAHARVIR',
            'paytouch2_truaxis': 'Paytouch2',
            'airpay_truaxis': 'Airpay_Truaxis'
        }
        
        # Normalize api_name for comparison
        api_name_lower = api_name.lower()
        
        # Check if this is a mapped display name
        if api_name_lower in api_name_map:
            db_api_name = api_name_map[api_name_lower]
        else:
            db_api_name = api_name
        
        # Build where condition based on API
        db_api_name_lower = db_api_name.lower()
        
        if db_api_name_lower == 'mudrape':
            # Mudrape with MUD_ prefix
            where_condition = "(pg_partner = %s AND txn_id LIKE %s) AND " + date_condition
            params = [db_api_name, 'MUD_%'] + date_params
        elif db_api_name_lower == 'viyonapay':
            # VIYONAPAY with VY_GROS prefix
            where_condition = "(pg_partner = %s AND txn_id LIKE %s) AND " + date_condition
            params = [db_api_name, 'VY_GROS%'] + date_params
        elif db_api_name_lower == 'viyonapay_jaharvir':
            # VIYONAPAY_JAHARVIR with VY_JHA prefix
            where_condition = "(pg_partner = %s AND txn_id LIKE %s) AND " + date_condition
            params = [db_api_name, 'VY_JHA%'] + date_params
        elif db_api_name_lower == 'paytouch2':
            # Paytouch2 with PT2_TRU prefix
            where_condition = "(pg_partner = %s AND txn_id LIKE %s) AND " + date_condition
            params = [db_api_name, 'PT2_TRU%'] + date_params
        elif db_api_name_lower == 'paytouch3_barringer':
            # Paytouch3_Barringer with PT3_BAR prefix
            where_condition = "(pg_partner = %s AND txn_id LIKE %s) AND " + date_condition
            params = [db_api_name, 'PT3_BAR%'] + date_params
        elif db_api_name_lower == 'airpay_truaxis':
            # Airpay_Truaxis with AR_TRU prefix
            where_condition = "(pg_partner = %s AND txn_id LIKE %s) AND " + date_condition
            params = [db_api_name, 'AR_TRU%'] + date_params
        else:
            # Exact match for all other APIs
            where_condition = "pg_partner = %s AND " + date_condition
            params = [db_api_name] + date_params
        
        query = (
            "SELECT "
            "    COUNT(*) as total_transactions, "
            "    COUNT(CASE WHEN status = 'SUCCESS' THEN 1 END) as success_count, "
            "    COALESCE(SUM(CASE WHEN status = 'SUCCESS' THEN amount ELSE 0 END), 0) as total_amount, "
            "    COALESCE(SUM(CASE WHEN status = 'SUCCESS' THEN (" + net_formula + ") ELSE 0 END), 0) as total_net_amount, "
            "    COALESCE(SUM(CASE WHEN status = 'SUCCESS' THEN charge_amount ELSE 0 END), 0) as total_charges "
            "FROM " + table + " "
            "WHERE " + where_condition
        )
        
        cursor.execute(query, params)
        stats = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'stats': {
                'total_transactions': stats['total_transactions'],
                'success_count': stats['success_count'],
                'total_amount': float(stats['total_amount']),
                'total_net_amount': float(stats['total_net_amount']),
                'total_charges': float(stats['total_charges'])
            }
        }), 200
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': str(e)}), 500


@api_ledger_bp.route('/merchant-wise', methods=['GET'])
@jwt_required()
def get_merchant_wise_stats():
    """Get merchant-wise statistics for a specific API"""
    try:
        api_name = request.args.get('api_name')
        service_type = request.args.get('service_type', 'PAYIN')
        period = request.args.get('period', 'today')
        from_date = request.args.get('from_date')
        to_date = request.args.get('to_date')
        
        if not api_name:
            return jsonify({'success': False, 'message': 'API name required'}), 400
        
        conn = get_db_connection()
        if not conn:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = conn.cursor()
        
        # Determine date condition
        if from_date and to_date:
            date_condition = "DATE(t.created_at) BETWEEN %s AND %s"
            date_params = [from_date, to_date]
        elif period == 'today':
            date_condition = "DATE(t.created_at) = CURDATE()"
            date_params = []
        elif period == 'yesterday':
            date_condition = "DATE(t.created_at) = DATE_SUB(CURDATE(), INTERVAL 1 DAY)"
            date_params = []
        elif period == 'last_7_days':
            date_condition = "DATE(t.created_at) >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)"
            date_params = []
        elif period == 'last_30_days':
            date_condition = "DATE(t.created_at) >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)"
            date_params = []
        else:
            date_condition = "DATE(t.created_at) = CURDATE()"
            date_params = []
        
        # Get merchant-wise statistics
        if service_type == 'PAYIN':
            table = 'payin_transactions'
            net_formula = 't.amount - COALESCE(t.charge_amount, 0)'
        else:
            table = 'payout_transactions'
            net_formula = 't.amount + COALESCE(t.charge_amount, 0)'
        
        # Map display names back to database pg_partner names
        api_name_map = {
            'mudrape': 'Mudrape',
            'viyonapay_grosmart': 'Viyonapay',
            'viyonapay_jaharvir': 'VIYONAPAY_JAHARVIR',
            'paytouch2_truaxis': 'Paytouch2',
            'airpay_truaxis': 'Airpay_Truaxis'
        }
        
        # Normalize and map api_name
        api_name_lower = api_name.lower()
        if api_name_lower in api_name_map:
            db_api_name = api_name_map[api_name_lower]
        else:
            db_api_name = api_name
        
        # Build where condition based on API
        db_api_name_lower = db_api_name.lower()
        
        if db_api_name_lower == 'mudrape':
            # Mudrape with MUD_ prefix
            where_condition = "(t.pg_partner = %s AND t.txn_id LIKE %s) AND " + date_condition
            params = [db_api_name, 'MUD_%'] + date_params
        elif db_api_name_lower == 'viyonapay':
            # VIYONAPAY with VY_GROS prefix
            where_condition = "(t.pg_partner = %s AND t.txn_id LIKE %s) AND " + date_condition
            params = [db_api_name, 'VY_GROS%'] + date_params
        elif db_api_name_lower == 'viyonapay_jaharvir':
            # VIYONAPAY_JAHARVIR with VY_JHA prefix
            where_condition = "(t.pg_partner = %s AND t.txn_id LIKE %s) AND " + date_condition
            params = [db_api_name, 'VY_JHA%'] + date_params
        elif db_api_name_lower == 'paytouch2':
            # Paytouch2 with PT2_TRU prefix
            where_condition = "(t.pg_partner = %s AND t.txn_id LIKE %s) AND " + date_condition
            params = [db_api_name, 'PT2_TRU%'] + date_params
        elif db_api_name_lower == 'paytouch3_barringer':
            # Paytouch3_Barringer with PT3_BAR prefix
            where_condition = "(t.pg_partner = %s AND t.txn_id LIKE %s) AND " + date_condition
            params = [db_api_name, 'PT3_BAR%'] + date_params
        elif db_api_name_lower == 'airpay_truaxis':
            # Airpay_Truaxis with AR_TRU prefix
            where_condition = "(t.pg_partner = %s AND t.txn_id LIKE %s) AND " + date_condition
            params = [db_api_name, 'AR_TRU%'] + date_params
        else:
            # Exact match for all other APIs
            where_condition = "t.pg_partner = %s AND " + date_condition
            params = [db_api_name] + date_params
        
        query = (
            "SELECT "
            "    t.merchant_id, "
            "    m.full_name as merchant_name, "
            "    COUNT(*) as total_transactions, "
            "    COUNT(CASE WHEN t.status = 'SUCCESS' THEN 1 END) as success_count, "
            "    COALESCE(SUM(CASE WHEN t.status = 'SUCCESS' THEN t.amount ELSE 0 END), 0) as total_amount, "
            "    COALESCE(SUM(CASE WHEN t.status = 'SUCCESS' THEN (" + net_formula + ") ELSE 0 END), 0) as total_net_amount, "
            "    COALESCE(SUM(CASE WHEN t.status = 'SUCCESS' THEN t.charge_amount ELSE 0 END), 0) as total_charges "
            "FROM " + table + " t "
            "LEFT JOIN merchants m ON t.merchant_id = m.merchant_id "
            "WHERE " + where_condition + " "
            "GROUP BY t.merchant_id, m.full_name "
            "ORDER BY total_net_amount DESC"
        )
        
        cursor.execute(query, params)
        merchant_stats = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        # Format response
        result = []
        for stat in merchant_stats:
            result.append({
                'merchant_id': stat['merchant_id'],
                'merchant_name': stat['merchant_name'] or stat['merchant_id'],
                'total_transactions': stat['total_transactions'],
                'success_count': stat['success_count'],
                'total_amount': float(stat['total_amount']),
                'total_net_amount': float(stat['total_net_amount']),
                'total_charges': float(stat['total_charges'])
            })
        
        return jsonify({'success': True, 'merchant_stats': result}), 200
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': str(e)}), 500


@api_ledger_bp.route('/date-wise', methods=['GET'])
@jwt_required()
def get_date_wise_stats():
    """Get date-wise statistics for a specific API"""
    try:
        api_name = request.args.get('api_name')
        service_type = request.args.get('service_type', 'PAYIN')
        from_date = request.args.get('from_date')
        to_date = request.args.get('to_date')
        
        if not api_name:
            return jsonify({'success': False, 'message': 'API name required'}), 400
        
        if not from_date or not to_date:
            return jsonify({'success': False, 'message': 'from_date and to_date are required'}), 400
        
        conn = get_db_connection()
        if not conn:
            return jsonify({'success': False, 'message': 'Database connection failed'}), 500
        
        cursor = conn.cursor()
        
        # Get date-wise statistics
        if service_type == 'PAYIN':
            table = 'payin_transactions'
            net_formula = 'amount - COALESCE(charge_amount, 0)'
        else:
            table = 'payout_transactions'
            net_formula = 'amount + COALESCE(charge_amount, 0)'
        
        # Map display names back to database pg_partner names
        api_name_map = {
            'mudrape': 'Mudrape',
            'viyonapay_grosmart': 'Viyonapay',
            'viyonapay_jaharvir': 'VIYONAPAY_JAHARVIR',
            'paytouch2_truaxis': 'Paytouch2'
        }
        
        # Normalize and map api_name
        api_name_lower = api_name.lower()
        if api_name_lower in api_name_map:
            db_api_name = api_name_map[api_name_lower]
        else:
            db_api_name = api_name
        
        # Build where condition based on API
        db_api_name_lower = db_api_name.lower()
        
        if db_api_name_lower == 'mudrape':
            # Mudrape with MUD_ prefix
            where_condition = "(pg_partner = %s AND txn_id LIKE %s) AND DATE(created_at) BETWEEN %s AND %s"
            params = [db_api_name, 'MUD_%', from_date, to_date]
        elif db_api_name_lower == 'viyonapay':
            # VIYONAPAY with VY_GROS prefix
            where_condition = "(pg_partner = %s AND txn_id LIKE %s) AND DATE(created_at) BETWEEN %s AND %s"
            params = [db_api_name, 'VY_GROS%', from_date, to_date]
        elif db_api_name_lower == 'viyonapay_jaharvir':
            # VIYONAPAY_JAHARVIR with VY_JHA prefix
            where_condition = "(pg_partner = %s AND txn_id LIKE %s) AND DATE(created_at) BETWEEN %s AND %s"
            params = [db_api_name, 'VY_JHA%', from_date, to_date]
        elif db_api_name_lower == 'paytouch2':
            # Paytouch2 with PT2_TRU prefix
            where_condition = "(pg_partner = %s AND txn_id LIKE %s) AND DATE(created_at) BETWEEN %s AND %s"
            params = [db_api_name, 'PT2_TRU%', from_date, to_date]
        elif db_api_name_lower == 'paytouch3_barringer':
            # Paytouch3_Barringer with PT3_BAR prefix
            where_condition = "(pg_partner = %s AND txn_id LIKE %s) AND DATE(created_at) BETWEEN %s AND %s"
            params = [db_api_name, 'PT3_BAR%', from_date, to_date]
        elif db_api_name_lower == 'airpay_truaxis':
            # Airpay_Truaxis with AR_TRU prefix
            where_condition = "(pg_partner = %s AND txn_id LIKE %s) AND DATE(created_at) BETWEEN %s AND %s"
            params = [db_api_name, 'AR_TRU%', from_date, to_date]
        else:
            # Exact match for all other APIs
            where_condition = "pg_partner = %s AND DATE(created_at) BETWEEN %s AND %s"
            params = [db_api_name, from_date, to_date]
        
        query = (
            "SELECT "
            "    DATE(created_at) as transaction_date, "
            "    COUNT(*) as total_transactions, "
            "    COUNT(CASE WHEN status = 'SUCCESS' THEN 1 END) as success_count, "
            "    COALESCE(SUM(CASE WHEN status = 'SUCCESS' THEN amount ELSE 0 END), 0) as total_amount, "
            "    COALESCE(SUM(CASE WHEN status = 'SUCCESS' THEN (" + net_formula + ") ELSE 0 END), 0) as total_net_amount, "
            "    COALESCE(SUM(CASE WHEN status = 'SUCCESS' THEN charge_amount ELSE 0 END), 0) as total_charges "
            "FROM " + table + " "
            "WHERE " + where_condition + " "
            "GROUP BY DATE(created_at) "
            "ORDER BY transaction_date DESC"
        )
        
        cursor.execute(query, params)
        date_stats = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        # Format response
        result = []
        for stat in date_stats:
            result.append({
                'date': stat['transaction_date'].strftime('%Y-%m-%d'),
                'total_transactions': stat['total_transactions'],
                'success_count': stat['success_count'],
                'total_amount': float(stat['total_amount']),
                'total_net_amount': float(stat['total_net_amount']),
                'total_charges': float(stat['total_charges'])
            })
        
        return jsonify({'success': True, 'date_stats': result}), 200
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': str(e)}), 500