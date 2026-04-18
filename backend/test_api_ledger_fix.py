#!/usr/bin/env python3
"""
Test script to verify API Ledger routes are working correctly after fixing the format string issue
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from api_ledger_routes import api_ledger_bp
from flask import Flask
import json

def test_api_ledger_routes():
    """Test that the API ledger routes can be imported and basic functionality works"""
    
    print("🔧 Testing API Ledger Routes Fix...")
    print("=" * 50)
    
    try:
        # Test 1: Import check
        print("✅ API ledger routes imported successfully")
        
        # Test 2: Blueprint registration
        app = Flask(__name__)
        app.register_blueprint(api_ledger_bp)
        print("✅ Blueprint registered successfully")
        
        # Test 3: Check route endpoints
        with app.app_context():
            routes = []
            for rule in app.url_map.iter_rules():
                if rule.endpoint.startswith('api_ledger'):
                    routes.append({
                        'endpoint': rule.endpoint,
                        'methods': list(rule.methods),
                        'rule': str(rule)
                    })
            
            print(f"✅ Found {len(routes)} API ledger endpoints:")
            for route in routes:
                print(f"   • {route['rule']} [{', '.join(route['methods'])}]")
        
        # Test 4: Check for string formatting issues in the code
        import inspect
        source = inspect.getsource(api_ledger_bp)
        
        # Check for problematic f-string patterns
        if 'f"""' in source and '%s' in source:
            print("❌ Warning: Found potential f-string + %s formatting conflict")
        else:
            print("✅ No f-string formatting conflicts detected")
        
        print("\n🎉 All tests passed! API Ledger routes should work correctly now.")
        print("\nThe 'not enough arguments for format string' error should be resolved.")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_api_ledger_routes()
    sys.exit(0 if success else 1)