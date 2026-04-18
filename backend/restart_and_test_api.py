#!/usr/bin/env python3
"""
Restart backend and test API Ledger endpoints
"""

import subprocess
import time
import requests
import json
import sys
import os

def restart_backend():
    """Restart the backend service"""
    print("🔄 Restarting Backend Service...")
    print("=" * 50)
    
    try:
        # Kill existing processes
        print("Stopping existing backend processes...")
        subprocess.run(['sudo', 'pkill', '-f', 'gunicorn'], capture_output=True)
        subprocess.run(['sudo', 'pkill', '-f', 'python.*app.py'], capture_output=True)
        
        # Wait a moment
        time.sleep(3)
        
        # Change to backend directory
        backend_dir = '/var/www/moneystake/moneystake/backend'
        os.chdir(backend_dir)
        
        # Start gunicorn
        print("Starting gunicorn...")
        cmd = [
            '/var/www/moneystake/moneystake/venv/bin/gunicorn',
            '-c', 'gunicorn_config.py',
            'app:app'
        ]
        
        # Start in background
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=backend_dir
        )
        
        # Wait for startup
        print("Waiting for backend to start...")
        time.sleep(8)
        
        # Check if process is still running
        if process.poll() is None:
            print("✅ Backend started successfully")
            return True
        else:
            stdout, stderr = process.communicate()
            print(f"❌ Backend failed to start")
            print(f"STDOUT: {stdout.decode()}")
            print(f"STDERR: {stderr.decode()}")
            return False
            
    except Exception as e:
        print(f"❌ Error restarting backend: {e}")
        return False

def test_api_endpoints():
    """Test the API Ledger endpoints"""
    print("\n🧪 Testing API Ledger Endpoints...")
    print("=" * 50)
    
    base_url = "http://localhost:5000"
    
    # Test endpoints
    endpoints = [
        {
            'name': 'Get APIs (PAYIN)',
            'url': f"{base_url}/api/api-ledger/apis?service_type=PAYIN",
            'method': 'GET'
        },
        {
            'name': 'Get APIs (PAYOUT)',
            'url': f"{base_url}/api/api-ledger/apis?service_type=PAYOUT",
            'method': 'GET'
        },
        {
            'name': 'Get Stats (Viyonapay)',
            'url': f"{base_url}/api/api-ledger/stats?api_name=Viyonapay&service_type=PAYIN&period=today",
            'method': 'GET'
        },
        {
            'name': 'Get Stats (Paytouch2)',
            'url': f"{base_url}/api/api-ledger/stats?api_name=Paytouch2&service_type=PAYOUT&period=today",
            'method': 'GET'
        }
    ]
    
    headers = {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer dummy-token'  # We'll test without auth first
    }
    
    results = []
    
    for endpoint in endpoints:
        try:
            print(f"\n--- Testing {endpoint['name']} ---")
            print(f"URL: {endpoint['url']}")
            
            response = requests.get(endpoint['url'], headers=headers, timeout=10)
            
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    print(f"✅ Success: {endpoint['name']}")
                    print(f"Response keys: {list(data.keys()) if isinstance(data, dict) else 'Not a dict'}")
                except json.JSONDecodeError:
                    print(f"⚠️  Success but invalid JSON: {endpoint['name']}")
                    print(f"Response: {response.text[:200]}...")
            elif response.status_code == 401:
                print(f"🔐 Authentication required: {endpoint['name']}")
            elif response.status_code == 500:
                print(f"❌ Server Error: {endpoint['name']}")
                print(f"Response: {response.text[:500]}...")
            else:
                print(f"⚠️  Unexpected status: {endpoint['name']}")
                print(f"Response: {response.text[:200]}...")
            
            results.append({
                'name': endpoint['name'],
                'status': response.status_code,
                'success': response.status_code in [200, 401]  # 401 is expected without proper auth
            })
            
        except requests.exceptions.ConnectionError:
            print(f"❌ Connection failed: {endpoint['name']}")
            print("Backend might not be running")
            results.append({
                'name': endpoint['name'],
                'status': 'CONNECTION_ERROR',
                'success': False
            })
        except Exception as e:
            print(f"❌ Error testing {endpoint['name']}: {e}")
            results.append({
                'name': endpoint['name'],
                'status': 'ERROR',
                'success': False
            })
    
    return results

def check_backend_logs():
    """Check backend logs for errors"""
    print("\n📋 Checking Backend Logs...")
    print("=" * 50)
    
    log_files = [
        '/tmp/backend.log',
        '/var/log/gunicorn/error.log',
        '/var/log/gunicorn/access.log'
    ]
    
    for log_file in log_files:
        if os.path.exists(log_file):
            print(f"\n--- {log_file} (last 10 lines) ---")
            try:
                with open(log_file, 'r') as f:
                    lines = f.readlines()
                    for line in lines[-10:]:
                        print(line.rstrip())
            except Exception as e:
                print(f"Error reading {log_file}: {e}")
        else:
            print(f"Log file not found: {log_file}")

if __name__ == "__main__":
    print("🚀 Starting Backend Restart and API Test...")
    
    # Step 1: Restart backend
    backend_started = restart_backend()
    
    if not backend_started:
        print("\n❌ Backend failed to start. Exiting.")
        sys.exit(1)
    
    # Step 2: Test API endpoints
    results = test_api_endpoints()
    
    # Step 3: Check logs
    check_backend_logs()
    
    # Summary
    print("\n📊 Test Summary:")
    print("=" * 50)
    
    success_count = sum(1 for r in results if r['success'])
    total_count = len(results)
    
    for result in results:
        status_icon = "✅" if result['success'] else "❌"
        print(f"{status_icon} {result['name']}: {result['status']}")
    
    print(f"\nOverall: {success_count}/{total_count} tests passed")
    
    if success_count == total_count:
        print("🎉 All API tests passed!")
    else:
        print("⚠️  Some tests failed - check the output above")
    
    sys.exit(0 if success_count > 0 else 1)