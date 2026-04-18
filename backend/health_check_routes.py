"""
Health Check Routes for AWS ALB
"""
from flask import Blueprint, jsonify
from database_pooled import get_db_connection
import time

health_bp = Blueprint('health', __name__)

@health_bp.route('/health', methods=['GET'])
def health_check():
    """
    Basic health check - returns 200 if server is running
    Used by ALB for quick health checks
    """
    return jsonify({
        'status': 'healthy',
        'service': 'moneystake-api',
        'timestamp': time.time()
    }), 200


@health_bp.route('/health/detailed', methods=['GET'])
def detailed_health_check():
    """
    Detailed health check - checks database connectivity
    Use this for monitoring dashboards
    """
    health_status = {
        'status': 'healthy',
        'service': 'moneystake-api',
        'timestamp': time.time(),
        'checks': {}
    }
    
    # Check database connection
    try:
        conn = get_db_connection()
        if conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
            conn.close()
            health_status['checks']['database'] = 'healthy'
        else:
            health_status['checks']['database'] = 'unhealthy'
            health_status['status'] = 'degraded'
    except Exception as e:
        health_status['checks']['database'] = f'unhealthy: {str(e)}'
        health_status['status'] = 'unhealthy'
    
    # Return appropriate status code
    status_code = 200 if health_status['status'] == 'healthy' else 503
    
    return jsonify(health_status), status_code


@health_bp.route('/health/ready', methods=['GET'])
def readiness_check():
    """
    Readiness check - indicates if server is ready to accept traffic
    """
    try:
        # Check if database is accessible
        conn = get_db_connection()
        if not conn:
            return jsonify({
                'status': 'not_ready',
                'reason': 'database_unavailable'
            }), 503
        
        conn.close()
        
        return jsonify({
            'status': 'ready',
            'service': 'moneystake-api'
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'not_ready',
            'reason': str(e)
        }), 503


@health_bp.route('/health/live', methods=['GET'])
def liveness_check():
    """
    Liveness check - indicates if server process is alive
    """
    return jsonify({
        'status': 'alive',
        'service': 'moneystake-api'
    }), 200
