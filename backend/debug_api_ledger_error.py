#!/usr/bin/env python3
"""
Debug script to identify the exact source of the "not enough arguments for format string" error
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_string_formatting():
    """Test the string formatting logic that's causing issues"""
    
    print("🔍 Debugging API Ledger Format String Error...")
    print("=" * 60)
    
    # Test the problematic formatting patterns
    try:
        # Simulate the variables used in the API ledger routes
        service_type = 'PAYIN'
        table = 'payin_transactions'
        net_formula = 'amount - COALESCE(charge_amount, 0)'
        
        # Test case 1: VIYONAPAY
        print("Test 1: VIYONAPAY formatting")
        api_name_lower = 'viyonapay'
        if api_name_lower == 'viyonapay':
            api_condition = "((pg_partner = 'VIYONAPAY' OR pg_partner = 'Viyonapay') AND (txn_id LIKE 'VY_GROS%' OR txn_id LIKE 'Viyonapay_Grosmart%'))"
            date_condition = "DATE(created_at) = CURDATE()"
            where_condition = api_condition + " AND " + date_condition
            params = []
            
            # Test the query formatting
            query = """
                SELECT 
                    COUNT(*) as total_transactions,
                    COUNT(CASE WHEN status = 'SUCCESS' THEN 1 END) as success_count,
                    COALESCE(SUM(CASE WHEN status = 'SUCCESS' THEN amount ELSE 0 END), 0) as total_amount,
                    COALESCE(SUM(CASE WHEN status = 'SUCCESS' THEN ({}) ELSE 0 END), 0) as total_net_amount,
                    COALESCE(SUM(CASE WHEN status = 'SUCCESS' THEN charge_amount ELSE 0 END), 0) as total_charges
                FROM {}
                WHERE {}
            """.format(net_formula, table, where_condition)
            
            print(f"✅ Query formatted successfully for VIYONAPAY")
            print(f"   Params: {params}")
            print(f"   Query length: {len(query)} chars")
        
        # Test case 2: Paytouch2
        print("\nTest 2: Paytouch2 formatting")
        api_name_lower = 'paytouch2'
        if api_name_lower == 'paytouch2':
            api_condition = "(pg_partner = 'Paytouch2' AND txn_id LIKE 'PT2_TRU%')"
            date_condition = "DATE(created_at) = CURDATE()"
            where_condition = api_condition + " AND " + date_condition
            params = []
            
            query = """
                SELECT 
                    COUNT(*) as total_transactions,
                    COUNT(CASE WHEN status = 'SUCCESS' THEN 1 END) as success_count,
                    COALESCE(SUM(CASE WHEN status = 'SUCCESS' THEN amount ELSE 0 END), 0) as total_amount,
                    COALESCE(SUM(CASE WHEN status = 'SUCCESS' THEN ({}) ELSE 0 END), 0) as total_net_amount,
                    COALESCE(SUM(CASE WHEN status = 'SUCCESS' THEN charge_amount ELSE 0 END), 0) as total_charges
                FROM {}
                WHERE {}
            """.format(net_formula, table, where_condition)
            
            print(f"✅ Query formatted successfully for Paytouch2")
            print(f"   Params: {params}")
            print(f"   Query length: {len(query)} chars")
        
        # Test case 3: Other APIs (the problematic case)
        print("\nTest 3: Other APIs formatting")
        api_name = 'SomeOtherAPI'
        date_condition = "DATE(created_at) = CURDATE()"
        where_condition = "pg_partner = %s AND " + date_condition
        params = [api_name]
        
        query = """
            SELECT 
                COUNT(*) as total_transactions,
                COUNT(CASE WHEN status = 'SUCCESS' THEN 1 END) as success_count,
                COALESCE(SUM(CASE WHEN status = 'SUCCESS' THEN amount ELSE 0 END), 0) as total_amount,
                COALESCE(SUM(CASE WHEN status = 'SUCCESS' THEN ({}) ELSE 0 END), 0) as total_net_amount,
                COALESCE(SUM(CASE WHEN status = 'SUCCESS' THEN charge_amount ELSE 0 END), 0) as total_charges
            FROM {}
            WHERE {}
        """.format(net_formula, table, where_condition)
        
        print(f"✅ Query formatted successfully for Other APIs")
        print(f"   Params: {params}")
        print(f"   Query length: {len(query)} chars")
        print(f"   Final query preview: {query[:200]}...")
        
        # Now test if the query would work with cursor.execute simulation
        print("\nTest 4: Simulating cursor.execute")
        
        # Check if there are unmatched %s placeholders
        percent_s_count = query.count('%s')
        param_count = len(params)
        
        print(f"   %s placeholders in query: {percent_s_count}")
        print(f"   Parameters provided: {param_count}")
        
        if percent_s_count != param_count:
            print(f"❌ MISMATCH! Query has {percent_s_count} %s but only {param_count} params")
            print("   This is likely the source of the error!")
        else:
            print("✅ Parameter count matches placeholder count")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during formatting test: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_actual_api_routes():
    """Check the actual API routes file for issues"""
    
    print("\n🔍 Checking actual API routes file...")
    print("=" * 60)
    
    try:
        with open('api_ledger_routes.py', 'r') as f:
            content = f.read()
        
        # Check for problematic patterns
        issues = []
        
        if 'f"""' in content:
            issues.append("Found f-string usage (f\"\"\") - this might conflict with %s")
        
        if content.count('%s') > 0:
            issues.append(f"Found {content.count('%s')} %s placeholders")
        
        if '.format(' in content:
            issues.append(f"Found {content.count('.format(')} .format() calls")
        
        if issues:
            print("⚠️  Potential issues found:")
            for issue in issues:
                print(f"   • {issue}")
        else:
            print("✅ No obvious formatting issues found")
        
        return True
        
    except Exception as e:
        print(f"❌ Error reading API routes file: {e}")
        return False

if __name__ == "__main__":
    print("Starting API Ledger Debug Session...")
    
    success1 = test_string_formatting()
    success2 = check_actual_api_routes()
    
    if success1 and success2:
        print("\n🎯 Debug completed successfully!")
        print("Check the output above for any mismatched parameter counts.")
    else:
        print("\n❌ Debug failed - check errors above")
    
    sys.exit(0 if (success1 and success2) else 1)