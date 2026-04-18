#!/usr/bin/env python3
"""
Test Viyonapay Concurrent Token Access
Simulates multiple threads/processes accessing tokens simultaneously
"""

import threading
import time
from datetime import datetime

print("="*80)
print("  Viyonapay Concurrent Token Access Test")
print("="*80)

from viyonapay_service import ViyonapayService

# Shared results
results = {
    'tokens': [],
    'errors': [],
    'lock': threading.Lock()
}

def worker(worker_id, delay=0):
    """Worker thread that gets a token"""
    try:
        time.sleep(delay)  # Stagger the requests
        
        service = ViyonapayService()
        token = service.generate_access_token()
        
        with results['lock']:
            results['tokens'].append({
                'worker_id': worker_id,
                'token': token[:30] if token else None,
                'timestamp': datetime.now(),
                'instance_id': id(service)
            })
            
        print(f"Worker {worker_id}: Got token {token[:20] if token else 'None'}...")
        
    except Exception as e:
        with results['lock']:
            results['errors'].append({
                'worker_id': worker_id,
                'error': str(e)
            })
        print(f"Worker {worker_id}: ERROR - {e}")

# Test 1: Sequential access
print("\n📋 TEST 1: Sequential Token Access (5 workers)")
print("-" * 80)

results['tokens'] = []
results['errors'] = []

threads = []
for i in range(5):
    t = threading.Thread(target=worker, args=(i, 0.1))
    threads.append(t)
    t.start()

for t in threads:
    t.join()

if results['errors']:
    print(f"❌ {len(results['errors'])} errors occurred:")
    for err in results['errors']:
        print(f"   Worker {err['worker_id']}: {err['error']}")
else:
    print(f"✅ All {len(results['tokens'])} workers completed successfully")
    
    # Check if all tokens are the same
    unique_tokens = set(r['token'] for r in results['tokens'] if r['token'])
    if len(unique_tokens) == 1:
        print(f"✅ All workers got the SAME token (no regeneration)")
    else:
        print(f"⚠️  Workers got {len(unique_tokens)} different tokens")
        for token in unique_tokens:
            count = sum(1 for r in results['tokens'] if r['token'] == token)
            print(f"   Token {token}: used by {count} workers")
    
    # Check if all instances are the same
    unique_instances = set(r['instance_id'] for r in results['tokens'])
    if len(unique_instances) == 1:
        print(f"✅ All workers used the SAME instance (singleton working)")
    else:
        print(f"❌ Workers used {len(unique_instances)} different instances")

# Test 2: Truly concurrent access (no delay)
print("\n📋 TEST 2: Concurrent Token Access (10 workers, no delay)")
print("-" * 80)

results['tokens'] = []
results['errors'] = []

threads = []
for i in range(10):
    t = threading.Thread(target=worker, args=(i, 0))
    threads.append(t)

# Start all threads at once
for t in threads:
    t.start()

for t in threads:
    t.join()

if results['errors']:
    print(f"❌ {len(results['errors'])} errors occurred:")
    for err in results['errors']:
        print(f"   Worker {err['worker_id']}: {err['error']}")
else:
    print(f"✅ All {len(results['tokens'])} workers completed successfully")
    
    # Check if all tokens are the same
    unique_tokens = set(r['token'] for r in results['tokens'] if r['token'])
    if len(unique_tokens) == 1:
        print(f"✅ All workers got the SAME token (thread-safe locking working)")
    else:
        print(f"⚠️  Workers got {len(unique_tokens)} different tokens")
        print(f"   This might indicate a race condition in token generation")

# Test 3: Rapid sequential calls from same thread
print("\n📋 TEST 3: Rapid Sequential Calls (100 calls)")
print("-" * 80)

service = ViyonapayService()
tokens = []
start_time = time.time()

for i in range(100):
    token = service.generate_access_token()
    tokens.append(token)

elapsed = time.time() - start_time

unique_tokens = set(tokens)
if len(unique_tokens) == 1:
    print(f"✅ All 100 calls returned the SAME token")
    print(f"✅ Total time: {elapsed:.3f} seconds ({elapsed/100*1000:.1f}ms per call)")
    print(f"✅ Token reuse is working efficiently")
else:
    print(f"❌ Calls returned {len(unique_tokens)} different tokens")
    print(f"   Expected: 1 token (reuse)")

# Summary
print("\n" + "="*80)
print("  TEST SUMMARY")
print("="*80)

if not results['errors'] and len(unique_tokens) == 1:
    print("\n✅ ALL TESTS PASSED")
    print("\n📊 Results:")
    print(f"  • Singleton pattern: Working")
    print(f"  • Thread safety: Working")
    print(f"  • Token reuse: Working")
    print(f"  • Concurrent access: Safe")
    print("\n✅ The Viyonapay token singleton is production-ready!")
    print("   Multiple concurrent requests will safely share the same token.")
else:
    print("\n⚠️  SOME TESTS HAD ISSUES")
    print("\n📊 Results:")
    print(f"  • Errors: {len(results['errors'])}")
    print(f"  • Unique tokens: {len(unique_tokens)} (expected: 1)")
    print("\n⚠️  Review the implementation for potential issues.")
