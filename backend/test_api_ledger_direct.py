#!/usr/bin/env python3
"""
Direct test of API Ledger routes to identify the exact formatting error
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_query_formatting():
    """Test the exact query formatting that's causing issues"""
    
    print("🔍 Testing Query Formatting...")
    print("=" * 50)
    
    # Test the exact scenario from the API
    try:
        # Simulate the parameters from the failing request
        api_name = 'Viyonapay'  # This is what's being passed from the frontend
        service_type = 'PAYIN'
        period = 'today'
        
        # Simulate the logic from get_api_stats function
        if service_type == 'PAYIN':
            table = 'payin_transactions'
            net_formula = 'amount - COALESCE(charge_amount, 0)'
        else:
            table = 'payout_transactions'
            net_formula = 'amount + COALESCE(charge_amount, 0)'
        
        # Date condition for 'today'
        date_condition = "DATE(created_at) = CURDATE()"
        date_params = []
        
        # API name logic
        api_name_lower = api_name.lower()
        
        print(f"API Name: {api_name}")
        print(f"API Name Lower: {api_name_lower}")
        print(f"Service Type: {service_type}")
        print(f"Period: {period}")
        
        if api_name_lower == 'viyonapay':
            print("✅ Matched VIYONAPAY condition")
            api_condition = "((pg_partner = 'VIYONAPAY' OR pg_partner = 'Viyonapay') AND (txn_id LIKE 'VY_GROS%' OR txn_id LIKE 'Viyonapay_Grosmart%'))"
            where_condition = api_condition + " AND " + date_condition
            params = date_params
        elif api_name_lower == 'paytouch2':
            print("✅ Matched Paytouch2 condition")
            api_condition = "(pg_partner = 'Paytouch2' AND txn_id LIKE 'PT2_TRU%')"
            where_condition = api_condition + " AND " + date_condition
            params = date_params
        elif api_name_lower == 'paytouch3_barringer':
            print("✅ Matched Paytouch3_Barringer condition")
            api_condition = "(pg_partner = 'Paytouch3_Barringer' AND txn_id LIKE 'PT3_BAR%')"
            where_condition = api_condition + " AND " + date_condition
            params = date_params
        else:
            print("✅ Using exact match condition")
            where_condition = "pg_partner = %s AND " + date_condition
            params = [api_name] + date_params
        
        print(f"Where condition: {where_condition}")
        print(f"Parameters: {params}")
        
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
        
        print(f"\n📝 Generated Query:")
        print(query)
        
        # Count placeholders vs parameters
        placeholder_count = query.count('%s')
        param_count = len(params)
        
        print(f"\n🔢 Placeholder Analysis:")
        print(f"   %s placeholders in query: {placeholder_count}")
        print(f"   Parameters provided: {param_count}")
        
        if placeholder_count != param_count:
            print(f"❌ MISMATCH! This is the source of the error!")
            print(f"   Query expects {placeholder_count} parameters but got {param_count}")
            
            # Show where the %s placeholders are
            lines = query.split('\n')
            for i, line in enumerate(lines):
                if '%s' in line:
                    print(f"   Line {i+1}: {line.strip()}")
        else:
            print("✅ Parameter count matches - this should work")
        
        return placeholder_count == param_count
        
    except Exception as e:
        print(f"❌ Error during test: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_all_api_scenarios():
    """Test all possible API scenarios"""
    
    print("\n🧪 Testing All API Scenarios...")
    print("=" * 50)
    
    test_cases = [
        ('Viyonapay', 'PAYIN'),
        ('Paytouch2', 'PAYOUT'),
        ('Paytouch3_Barringer', 'PAYOUT'),
        ('SomeOtherAPI', 'PAYIN'),
        ('AnotherAPI', 'PAYOUT')
    ]
    
    all_passed = True
    
    for api_name, service_type in test_cases:
        print(f"\n--- Testing {api_name} ({service_type}) ---")
        
        try:
            # Simulate the exact logic
            if service_type == 'PAYIN':
                table = 'payin_transactions'
                net_formula = 'amount - COALESCE(charge_amount, 0)'
            else:
                table = 'payout_transactions'
                net_formula = 'amount + COALESCE(charge_amount, 0)'
            
            date_condition = "DATE(created_at) = CURDATE()"
            date_params = []
            
            api_name_lower = api_name.lower()
            
            if api_name_lower == 'viyonapay':
                api_condition = "((pg_partner = 'VIYONAPAY' OR pg_partner = 'Viyonapay') AND (txn_id LIKE 'VY_GROS%' OR txn_id LIKE 'Viyonapay_Grosmart%'))"
                where_condition = api_condition + " AND " + date_condition
                params = date_params
            elif api_name_lower == 'paytouch2':
                api_condition = "(pg_partner = 'Paytouch2' AND txn_id LIKE 'PT2_TRU%')"
                where_condition = api_condition + " AND " + date_condition
                params = date_params
            elif api_name_lower == 'paytouch3_barringer':
                api_condition = "(pg_partner = 'Paytouch3_Barringer' AND txn_id LIKE 'PT3_BAR%')"
                where_condition = api_condition + " AND " + date_condition
                params = date_params
            else:
                where_condition = "pg_partner = %s AND " + date_condition
                params = [api_name] + date_params
            
            query = """
                SELECT COUNT(*) as total_transactions
                FROM {}
                WHERE {}
            """.format(table, where_condition)
            
            placeholder_count = query.count('%s')
            param_count = len(params)
            
            if placeholder_count == param_count:
                print(f"✅ {api_name}: OK ({placeholder_count} placeholders, {param_count} params)")
            else:
                print(f"❌ {api_name}: FAIL ({placeholder_count} placeholders, {param_count} params)")
                all_passed = False
                
        except Exception as e:
            print(f"❌ {api_name}: ERROR - {e}")
            all_passed = False
    
    return all_passed

if __name__ == "__main__":
    print("🚀 Starting Direct API Ledger Test...")
    
    success1 = test_query_formatting()
    success2 = test_all_api_scenarios()
    
    if success1 and success2:
        print("\n🎉 All tests passed! The formatting should work correctly.")
    else:
        print("\n❌ Some tests failed - check the output above for issues.")
    
    sys.exit(0 if (success1 and success2) else 1)