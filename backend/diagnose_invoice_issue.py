#!/usr/bin/env python3
"""
Quick diagnostic script to identify the invoice endpoint issue
"""
import sys
import os
import requests

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def check_flask_app():
    """Check if Flask app can be imported and route exists"""
    print("1. Checking Flask app configuration...")
    print("-" * 80)
    
    try:
        from app import app
        print("✓ Flask app imported successfully")
        
        # Check if route exists
        invoice_routes = [str(rule) for rule in app.url_map.iter_rules() 
                         if 'create-invoice' in str(rule)]
        
        if invoice_routes:
            print(f"✓ Invoice route found: {invoice_routes[0]}")
            return True
        else:
            print("✗ Invoice route NOT found in Flask app")
            print("\nAll /api/payin routes:")
            payin_routes = [str(rule) for rule in app.url_map.iter_rules() 
                           if '/api/payin' in str(rule)]
            for route in payin_routes[:10]:
                print(f"  - {route}")
            return False
            
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_gunicorn_process():
    """Check if gunicorn is running"""
    print("\n2. Checking Gunicorn process...")
    print("-" * 80)
    
    import subprocess
    try:
        result = subprocess.run(
            ['ps', 'aux'],
            capture_output=True,
            text=True
        )
        
        gunicorn_processes = [line for line in result.stdout.split('\n') 
                             if 'gunicorn' in line and 'moneystake' in line]
        
        if gunicorn_processes:
            print(f"✓ Found {len(gunicorn_processes)} Gunicorn processes")
            print(f"  Master process: {gunicorn_processes[0][:100]}...")
            return True
        else:
            print("✗ No Gunicorn processes found")
            return False
            
    except Exception as e:
        print(f"✗ Error checking processes: {e}")
        return False

def check_local_endpoint():
    """Check if endpoint responds on localhost"""
    print("\n3. Checking local endpoint (127.0.0.1:5000)...")
    print("-" * 80)
    
    try:
        # Try health check first
        response = requests.get('http://127.0.0.1:5000/api/health', timeout=5)
        print(f"✓ Local API is responding (health check: {response.status_code})")
        
        # Try invoice endpoint with GET (should get 405 or 401)
        response = requests.get(
            'http://127.0.0.1:5000/api/payin/admin/create-invoice/test',
            timeout=5
        )
        
        if response.status_code == 401:
            print("✓ Invoice endpoint exists (401 Unauthorized - needs token)")
            return True
        elif response.status_code == 405:
            print("✓ Invoice endpoint exists (405 Method Not Allowed - needs POST)")
            return True
        elif response.status_code == 404:
            print("✗ Invoice endpoint returns 404 (not found)")
            return False
        else:
            print(f"? Invoice endpoint returned {response.status_code}")
            print(f"  Content-Type: {response.headers.get('content-type')}")
            return None
            
    except requests.exceptions.ConnectionError:
        print("✗ Cannot connect to local API (is Gunicorn running?)")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def check_nginx_config():
    """Check nginx configuration"""
    print("\n4. Checking nginx configuration...")
    print("-" * 80)
    
    import subprocess
    try:
        # Test nginx config
        result = subprocess.run(
            ['sudo', 'nginx', '-t'],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print("✓ Nginx configuration is valid")
        else:
            print("✗ Nginx configuration has errors:")
            print(result.stderr)
            
        # Check if nginx is running
        result = subprocess.run(
            ['systemctl', 'is-active', 'nginx'],
            capture_output=True,
            text=True
        )
        
        if result.stdout.strip() == 'active':
            print("✓ Nginx is running")
            return True
        else:
            print("✗ Nginx is not running")
            return False
            
    except Exception as e:
        print(f"? Could not check nginx: {e}")
        return None

def check_remote_endpoint():
    """Check if endpoint responds via HTTPS"""
    print("\n5. Checking remote endpoint (https://api.moneystake.in)...")
    print("-" * 80)
    
    try:
        # Try health check
        response = requests.get('https://api.moneystake.in/api/health', timeout=10)
        print(f"✓ Remote API is responding (health check: {response.status_code})")
        
        # Try invoice endpoint with GET
        response = requests.get(
            'https://api.moneystake.in/api/payin/admin/create-invoice/test',
            timeout=10
        )
        
        content_type = response.headers.get('content-type', '')
        
        if 'text/html' in content_type:
            print("✗ Endpoint returns HTML (nginx error page)")
            print(f"  Status: {response.status_code}")
            print(f"  This means the request is not reaching Flask")
            return False
        elif response.status_code == 401:
            print("✓ Endpoint exists (401 Unauthorized - needs token)")
            return True
        elif response.status_code == 405:
            print("✓ Endpoint exists (405 Method Not Allowed - needs POST)")
            return True
        elif response.status_code == 404:
            print("✗ Endpoint returns 404 (not found)")
            return False
        else:
            print(f"? Endpoint returned {response.status_code}")
            return None
            
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def main():
    """Run all diagnostic checks"""
    print("=" * 80)
    print("INVOICE ENDPOINT DIAGNOSTIC")
    print("=" * 80)
    print()
    
    results = {
        'flask_app': check_flask_app(),
        'gunicorn': check_gunicorn_process(),
        'local_endpoint': check_local_endpoint(),
        'nginx': check_nginx_config(),
        'remote_endpoint': check_remote_endpoint()
    }
    
    print("\n" + "=" * 80)
    print("DIAGNOSTIC SUMMARY")
    print("=" * 80)
    
    for check, result in results.items():
        status = "✓ PASS" if result else ("✗ FAIL" if result is False else "? UNKNOWN")
        print(f"{check.replace('_', ' ').title():20} : {status}")
    
    print("\n" + "=" * 80)
    print("RECOMMENDATIONS")
    print("=" * 80)
    
    if not results['flask_app']:
        print("• The invoice route is not registered in Flask app")
        print("  → Check if payin_routes.py is imported in app.py")
        print("  → Check if the route decorator is correct")
    
    if not results['gunicorn']:
        print("• Gunicorn is not running")
        print("  → Restart the service: sudo systemctl restart moneystake-api.service")
    
    if results['local_endpoint'] and not results['remote_endpoint']:
        print("• Local endpoint works but remote doesn't")
        print("  → This is an nginx configuration or routing issue")
        print("  → Check nginx logs: sudo tail -f /var/log/nginx/api.moneystake.in.error.log")
        print("  → Restart nginx: sudo systemctl restart nginx")
    
    if not results['local_endpoint'] and results['flask_app']:
        print("• Flask app has the route but it's not responding")
        print("  → Restart Gunicorn: sudo systemctl restart moneystake-api.service")
        print("  → Check logs: sudo journalctl -u moneystake-api.service -f")
    
    print()

if __name__ == "__main__":
    main()
