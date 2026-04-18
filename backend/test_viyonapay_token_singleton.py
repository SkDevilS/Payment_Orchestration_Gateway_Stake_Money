#!/usr/bin/env python3
"""
Test Viyonapay Token Singleton Implementation
Verifies that multiple instances share the same token
"""

import sys
import time
from datetime import datetime

print("="*80)
print("  Viyonapay Token Singleton Test")
print("="*80)

# Test 1: Multiple instances should be the same object
print("\n📋 TEST 1: Singleton Pattern")
print("-" * 80)

from viyonapay_service import ViyonapayService, viyonapay_service

instance1 = ViyonapayService()
instance2 = ViyonapayService()
instance3 = viyonapay_service

print(f"Instance 1 ID: {id(instance1)}")
print(f"Instance 2 ID: {id(instance2)}")
print(f"Instance 3 ID: {id(instance3)}")

if instance1 is instance2 is instance3:
    print("✅ All instances are the SAME object (singleton working)")
else:
    print("❌ Instances are DIFFERENT objects (singleton NOT working)")
    sys.exit(1)

# Test 2: Token sharing across instances
print("\n📋 TEST 2: Token Sharing")
print("-" * 80)

print("\n🔑 Generating token with instance1...")
token1 = instance1.generate_access_token()

if not token1:
    print("❌ Failed to generate token")
    sys.exit(1)

print(f"✓ Token generated: {token1[:20]}...")
print(f"✓ Token expiry: {instance1._token_expiry}")

print("\n🔍 Checking if instance2 has the same token...")
token2 = instance2.generate_access_token()

if token1 == token2:
    print("✅ Instance2 returned the SAME token (no new generation)")
else:
    print("❌ Instance2 returned a DIFFERENT token (token not shared)")
    sys.exit(1)

print("\n🔍 Checking if instance3 has the same token...")
token3 = instance3.generate_access_token()

if token1 == token3:
    print("✅ Instance3 returned the SAME token (no new generation)")
else:
    print("❌ Instance3 returned a DIFFERENT token (token not shared)")
    sys.exit(1)

# Test 3: Class-level token storage
print("\n📋 TEST 3: Class-Level Token Storage")
print("-" * 80)

print(f"Instance1._access_token: {instance1._access_token[:20] if instance1._access_token else None}...")
print(f"Instance2._access_token: {instance2._access_token[:20] if instance2._access_token else None}...")
print(f"Instance3._access_token: {instance3._access_token[:20] if instance3._access_token else None}...")

if (instance1._access_token == instance2._access_token == instance3._access_token):
    print("✅ All instances share the SAME class-level token")
else:
    print("❌ Instances have DIFFERENT tokens")
    sys.exit(1)

# Test 4: Token expiry check
print("\n📋 TEST 4: Token Expiry Check")
print("-" * 80)

if instance1._token_expiry:
    remaining = (instance1._token_expiry - datetime.now()).total_seconds()
    print(f"✓ Token expires in: {int(remaining)} seconds")
    
    if remaining > 1700 and remaining < 1800:  # Should be ~29 minutes (1740 seconds)
        print("✅ Token expiry is set correctly (~29 minutes)")
    else:
        print(f"⚠️  Token expiry seems unusual: {int(remaining)} seconds")
else:
    print("❌ Token expiry not set")
    sys.exit(1)

# Test 5: Simulate concurrent access
print("\n📋 TEST 5: Simulated Concurrent Access")
print("-" * 80)

print("Creating 5 new instances and checking tokens...")
instances = [ViyonapayService() for _ in range(5)]

all_same = all(inst._access_token == token1 for inst in instances)

if all_same:
    print("✅ All 5 new instances share the SAME token")
else:
    print("❌ New instances have DIFFERENT tokens")
    sys.exit(1)

# Test 6: Token reuse (should not generate new token)
print("\n📋 TEST 6: Token Reuse")
print("-" * 80)

print("Calling generate_access_token() 10 times rapidly...")
tokens = []
for i in range(10):
    t = instance1.generate_access_token()
    tokens.append(t)
    time.sleep(0.1)

if all(t == token1 for t in tokens):
    print("✅ All 10 calls returned the SAME token (no regeneration)")
else:
    print("❌ Some calls generated NEW tokens (should reuse existing)")
    sys.exit(1)

# Summary
print("\n" + "="*80)
print("  ✅ ALL TESTS PASSED")
print("="*80)
print("\n📊 Summary:")
print(f"  • Singleton pattern: Working")
print(f"  • Token sharing: Working")
print(f"  • Class-level storage: Working")
print(f"  • Token reuse: Working")
print(f"  • Current token: {token1[:30]}...")
print(f"  • Expires in: {int((instance1._token_expiry - datetime.now()).total_seconds())} seconds")
print("\n✅ Viyonapay token singleton is working correctly!")
print("   Only ONE token will be active across the entire application.")
print("   This prevents token invalidation issues.")
