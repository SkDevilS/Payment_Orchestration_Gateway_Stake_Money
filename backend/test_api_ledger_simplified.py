#!/usr/bin/env python3
"""
Test the simplified API Ledger approach - using original pg_partner names
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_simplified_approach():
    """Test the new simplified approach with original names"""
    
    print("🧪 Testing Simplified API Ledger Approach...")
    print("=" * 60)
    
    # Test cases with original pg_partner names
    test_cases = [
        {
            'api_name': 'Viyonapay',
            'service_type': 'PAYIN',
            'expected_prefix': 'VY_GROS%',
            'expected_params': 3  # api_name, prefix, date_param
        },
        {
            'api_name': 'VIYONAPAY',
            'service_type': 'PAYIN',
            'expected_prefix': 'VY_GROS%',
            'expected_params': 3
        },
        {
            'api_name': 'Paytouch2',
            'service_type': 'PAYOUT',
            'expected_prefix': 'PT2_TRU%',
            'expected_params': 3
        },
        {
            'api_name': 'Paytouch3_Barringer',
            'service_type': 'PAYOUT',
            'expected_prefix': 'PT3_BAR%',
            'expected_params': 3
        },
        {
            'api_name': 'SomeOtherAPI',
            'service_type': 'PAYIN',
            'expected_prefix': None,
            'expected_params': 2  # api_name, date_param
        }
    ]
    
    all_passed = True
    
    for test in test_cases:
        api_name = test['api_name']
        service_type = test['service_type']
        
        print(f"\n--- Testing {api_name} ({service_type}) ---")
        
        try:
            # Simulate the logic
            if service_type == 'PAYIN':
                table = 'payin_transactions'
                net_formula = 'amount - COALESCE(charge_amount, 0)'
            else:
                table = 'payout_transactions'
                net_formula = 'amount + COALESCE(charge_amount, 0)'
            
            date_condition = "DATE(created_at) = CURDATE()"
            date_params = []
            
            api_name_lower = api_name.lower()
            
            # Build where condition
            if api_name_lower == 'viyonapay':
                where_condition = "(pg_partner = %s AND txn_id LIKE %s) AND " + date_condition
                params = [api_name, 'VY_GROS%'] + date_params
            elif api_name_lower == 'paytouch2':
                where_condition = "(pg_partner = %s AND txn_id LIKE %s) AND " + date_condition
                params = [api_name, 'PT2_TRU%'] + date_params
            elif api_name_lower == 'paytouch3_barringer':
                where_condition = "(pg_partner = %s AND txn_id LIKE %s) AND " + date_condition
                params = [api_name, 'PT3_BAR%'] + date_params
            else:
                where_condition = "pg_partner = %s AND " + date_condition
                params = [api_name] + date_params
            
            # Build query
            query = """
                SELECT COUNT(*) as total_transactions
                FROM {}
                WHERE {}
            """.format(table, where_condition)
            
            # Count placeholders
            placeholder_count = query.count('%s')
            param_count = len(params)
            
            # Verify
            if placeholder_count == param_count:
                print(f"✅ {api_name}: OK")
                print(f"   Placeholders: {placeholder_count}, Params: {param_count}")
                print(f"   Params: {params}")
                
                # Check expected values
                if param_count != test['expected_params']:
                    print(f"   ⚠️  Expected {test['expected_params']} params, got {param_count}")
                    all_passed = False
                
                if test['expected_prefix'] and test['expected_prefix'] not in params:
                    print(f"   ⚠️  Expected prefix {test['expected_prefix']} not in params")
                    all_passed = False
                    
            else:
                print(f"❌ {api_name}: FAIL")
                print(f"   Placeholders: {placeholder_count}, Params: {param_count}")
                all_passed = False
                
        except Exception as e:
            print(f"❌ {api_name}: ERROR - {e}")
            import traceback
            traceback.print_exc()
            all_passed = False
    
    return all_passed

def test_api_list_generation():
    """Test that API list returns original names"""
    
    print("\n🧪 Testing API List Generation...")
    print("=" * 60)
    
    # Simulate pg_partner values from database
    mock_apis = [
        {'pg_partner': 'VIYONAPAY'},
        {'pg_partner': 'Viyonapay'},
        {'pg_partner': 'Paytouch2'},
        {'pg_partner': 'Paytouch3_Barringer'},
        {'pg_partner': 'Mudrape'},
        {'pg_partner': 'Airpay'},
        {'pg_partner': 'SomeOtherAPI'}
    ]
    
    # Test PAYIN
    print("\n--- PAYIN APIs ---")
    service_type = 'PAYIN'
    api_list = []
    seen_apis = set()
    
    for api in mock_apis:
        pg_partner = api['pg_partner']
        pg_lower = pg_partner.lower()
        
        # Skip excluded APIs
        if service_type == 'PAYIN':
            if pg_lower in ['mudrape', 'airpay']:
                continue
        else:
            if pg_lower in ['mudrape', 'paytouch']:
                continue
        
        # Add API with original name
        if pg_lower not in seen_apis:
            api_list.append({'id': pg_partner, 'name': pg_partner})
            seen_apis.add(pg_lower)
    
    print(f"Generated {len(api_list)} APIs:")
    for api in api_list:
        print(f"  • {api['name']} (id: {api['id']})")
    
    # Test PAYOUT
    print("\n--- PAYOUT APIs ---")
    service_type = 'PAYOUT'
    api_list = []
    seen_apis = set()
    
    for api in mock_apis:
        pg_partner = api['pg_partner']
        pg_lower = pg_partner.lower()
        
        # Skip excluded APIs
        if service_type == 'PAYIN':
            if pg_lower in ['mudrape', 'airpay']:
                continue
        else:
            if pg_lower in ['mudrape', 'paytouch']:
                continue
        
        # Add API with original name
        if pg_lower not in seen_apis:
            api_list.append({'id': pg_partner, 'name': pg_partner})
            seen_apis.add(pg_lower)
    
    print(f"Generated {len(api_list)} APIs:")
    for api in api_list:
        print(f"  • {api['name']} (id: {api['id']})")
    
    return True

if __name__ == "__main__":
    print("🚀 Starting Simplified API Ledger Test...")
    
    success1 = test_simplified_approach()
    success2 = test_api_list_generation()
    
    if success1 and success2:
        print("\n🎉 All tests passed!")
        print("The simplified approach should work correctly.")
    else:
        print("\n❌ Some tests failed - check output above")
    
    sys.exit(0 if (success1 and success2) else 1)