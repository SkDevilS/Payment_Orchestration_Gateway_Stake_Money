#!/usr/bin/env python3
"""
Check Flask Routes - Verify invoice endpoint is registered
"""
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def check_routes():
    """Check all registered Flask routes"""
    print("=" * 80)
    print("FLASK ROUTES CHECKER")
    print("=" * 80)
    
    try:
        # Import the Flask app
        print("\n1. Importing Flask app...")
        from app import app
        print("✓ Flask app imported successfully")
        
        # Get all routes
        print("\n2. Registered routes:")
        print("-" * 80)
        
        routes = []
        for rule in app.url_map.iter_rules():
            routes.append({
                'endpoint': rule.endpoint,
                'methods': ','.join(sorted(rule.methods - {'HEAD', 'OPTIONS'})),
                'path': str(rule)
            })
        
        # Sort by path
        routes.sort(key=lambda x: x['path'])
        
        # Print all routes
        invoice_found = False
        payin_routes = []
        
        for route in routes:
            path = route['path']
            methods = route['methods']
            endpoint = route['endpoint']
            
            # Check for invoice endpoint
            if 'create-invoice' in path:
                invoice_found = True
                print(f"✓ FOUND: {methods:8} {path:50} -> {endpoint}")
            elif '/api/payin' in path:
                payin_routes.append(route)
        
        print("\n3. Invoice endpoint status:")
        print("-" * 80)
        if invoice_found:
            print("✓ Invoice endpoint IS registered")
        else:
            print("✗ Invoice endpoint NOT found")
            print("\nAll /api/payin routes:")
            for route in payin_routes:
                print(f"  {route['methods']:8} {route['path']}")
        
        # Check for admin routes
        print("\n4. Admin-related payin routes:")
        print("-" * 80)
        admin_routes = [r for r in routes if '/api/payin' in r['path'] and 'admin' in r['path']]
        if admin_routes:
            for route in admin_routes:
                print(f"  {route['methods']:8} {route['path']:50} -> {route['endpoint']}")
        else:
            print("  No admin routes found under /api/payin")
        
        # Check blueprints
        print("\n5. Registered blueprints:")
        print("-" * 80)
        for blueprint_name, blueprint in app.blueprints.items():
            print(f"  - {blueprint_name}: {blueprint.url_prefix or '/'}")
        
        print("\n" + "=" * 80)
        
        return invoice_found
        
    except ImportError as e:
        print(f"✗ Failed to import Flask app: {e}")
        print("\nMake sure you're running this from the backend directory")
        print("and all dependencies are installed in the virtual environment")
        return False
    except Exception as e:
        print(f"✗ Error checking routes: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    found = check_routes()
    sys.exit(0 if found else 1)
