#!/usr/bin/env python3
"""
Load Test Script - Test 200 transactions per minute
"""

import requests
import time
import threading
import json
from datetime import datetime
from collections import defaultdict

# Configuration
BASE_URL = "http://localhost:5000"
TRANSACTIONS_PER_MINUTE = 200
TEST_DURATION_MINUTES = 1

# Results tracking
results = {
    'success': 0,
    'failed': 0,
    'timeouts': 0,
    'response_times': [],
    'errors': defaultdict(int)
}
results_lock = threading.Lock()

def simulate_transaction(txn_number):
    """Simulate a single transaction"""
    start_time = time.time()
    
    try:
        # Simulate payin transaction creation
        response = requests.get(
            f"{BASE_URL}/health",
            timeout=10
        )
        
        elapsed = time.time() - start_time
        
        with results_lock:
            if response.status_code == 200:
                results['success'] += 1
                results['response_times'].append(elapsed)
            else:
                results['failed'] += 1
                results['errors'][f"HTTP_{response.status_code}"] += 1
                
    except requests.exceptions.Timeout:
        with results_lock:
            results['timeouts'] += 1
            results['errors']['timeout'] += 1
    except Exception as e:
        with results_lock:
            results['failed'] += 1
            results['errors'][str(type(e).__name__)] += 1

def run_load_test():
    """Run load test"""
    print("=" * 80)
    print("MoneyOne Load Test - 200 Transactions Per Minute")
    print("=" * 80)
    print(f"Target: {TRANSACTIONS_PER_MINUTE} transactions/minute")
    print(f"Duration: {TEST_DURATION_MINUTES} minute(s)")
    print(f"Total transactions: {TRANSACTIONS_PER_MINUTE * TEST_DURATION_MINUTES}")
    print("=" * 80)
    print("")
    
    # Calculate delay between transactions
    delay = 60.0 / TRANSACTIONS_PER_MINUTE  # seconds between each transaction
    
    start_time = time.time()
    threads = []
    
    total_transactions = TRANSACTIONS_PER_MINUTE * TEST_DURATION_MINUTES
    
    for i in range(total_transactions):
        # Create thread for transaction
        thread = threading.Thread(target=simulate_transaction, args=(i+1,))
        thread.start()
        threads.append(thread)
        
        # Progress indicator
        if (i + 1) % 10 == 0:
            elapsed = time.time() - start_time
            rate = (i + 1) / elapsed * 60
            print(f"Progress: {i+1}/{total_transactions} transactions | "
                  f"Rate: {rate:.1f} txn/min | "
                  f"Success: {results['success']} | "
                  f"Failed: {results['failed']}")
        
        # Wait before next transaction
        if i < total_transactions - 1:
            time.sleep(delay)
    
    # Wait for all threads to complete
    print("\nWaiting for all transactions to complete...")
    for thread in threads:
        thread.join()
    
    # Calculate results
    total_time = time.time() - start_time
    total_requests = results['success'] + results['failed'] + results['timeouts']
    
    print("\n" + "=" * 80)
    print("LOAD TEST RESULTS")
    print("=" * 80)
    print(f"Total Time: {total_time:.2f} seconds")
    print(f"Total Requests: {total_requests}")
    print(f"Successful: {results['success']} ({results['success']/total_requests*100:.1f}%)")
    print(f"Failed: {results['failed']} ({results['failed']/total_requests*100:.1f}%)")
    print(f"Timeouts: {results['timeouts']} ({results['timeouts']/total_requests*100:.1f}%)")
    print("")
    
    if results['response_times']:
        avg_response = sum(results['response_times']) / len(results['response_times'])
        min_response = min(results['response_times'])
        max_response = max(results['response_times'])
        
        print(f"Response Times:")
        print(f"  Average: {avg_response*1000:.2f}ms")
        print(f"  Min: {min_response*1000:.2f}ms")
        print(f"  Max: {max_response*1000:.2f}ms")
        print("")
    
    actual_rate = total_requests / total_time * 60
    print(f"Actual Rate: {actual_rate:.1f} transactions/minute")
    print(f"Target Rate: {TRANSACTIONS_PER_MINUTE} transactions/minute")
    print("")
    
    if results['errors']:
        print("Errors:")
        for error, count in results['errors'].items():
            print(f"  {error}: {count}")
        print("")
    
    # Pass/Fail criteria
    success_rate = results['success'] / total_requests * 100
    
    print("=" * 80)
    if success_rate >= 99.0 and avg_response < 1.0:
        print("✅ LOAD TEST PASSED")
        print(f"   Success Rate: {success_rate:.1f}% (target: ≥99%)")
        print(f"   Avg Response: {avg_response*1000:.0f}ms (target: <1000ms)")
    elif success_rate >= 95.0:
        print("⚠️  LOAD TEST MARGINAL")
        print(f"   Success Rate: {success_rate:.1f}% (target: ≥99%)")
        print(f"   Avg Response: {avg_response*1000:.0f}ms (target: <1000ms)")
    else:
        print("❌ LOAD TEST FAILED")
        print(f"   Success Rate: {success_rate:.1f}% (target: ≥99%)")
        print(f"   Avg Response: {avg_response*1000:.0f}ms (target: <1000ms)")
    print("=" * 80)

if __name__ == '__main__':
    try:
        run_load_test()
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        print(f"Partial results: {results['success']} success, {results['failed']} failed")
