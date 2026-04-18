"""
Test Viyonapay Jaharvir Credentials
Diagnose token generation issues
"""

import os
from config import Config

print("="*80)
print("VIYONAPAY JAHARVIR CREDENTIALS CHECK")
print("="*80)

# Check environment variables
print("\n1. ENVIRONMENT VARIABLES:")
print("-" * 80)

credentials = {
    'CLIENT_ID': Config.VIYONAPAY_JAHARVIR_CLIENT_ID,
    'CLIENT_SECRET': Config.VIYONAPAY_JAHARVIR_CLIENT_SECRET,
    'API_KEY': Config.VIYONAPAY_JAHARVIR_API_KEY,
    'VPA': Config.VIYONAPAY_JAHARVIR_VPA,
    'CLIENT_PRIVATE_KEY_PATH': Config.VIYONAPAY_JAHARVIR_CLIENT_PRIVATE_KEY_PATH,
    'SERVER_PUBLIC_KEY_PATH': Config.VIYONAPAY_JAHARVIR_SERVER_PUBLIC_KEY_PATH,
}

all_set = True
for key, value in credentials.items():
    if value and value.strip():
        if 'KEY' in key or 'SECRET' in key:
            print(f"✓ {key}: {value[:10]}... (length: {len(value)})")
        else:
            print(f"✓ {key}: {value}")
    else:
        print(f"✗ {key}: NOT SET")
        all_set = False

if not all_set:
    print("\n❌ ERROR: Some credentials are missing!")
    print("Please check your backend/.env file")
    exit(1)

# Check key files
print("\n2. RSA KEY FILES:")
print("-" * 80)

private_key_path = Config.VIYONAPAY_JAHARVIR_CLIENT_PRIVATE_KEY_PATH
public_key_path = Config.VIYONAPAY_JAHARVIR_SERVER_PUBLIC_KEY_PATH

print(f"Private key path: {private_key_path}")
if os.path.exists(private_key_path):
    print(f"✓ Private key file exists")
    with open(private_key_path, 'r') as f:
        content = f.read()
        if '-----BEGIN' in content and '-----END' in content:
            print(f"✓ Private key format looks valid")
        else:
            print(f"✗ Private key format looks invalid")
else:
    print(f"✗ Private key file NOT FOUND")
    all_set = False

print(f"\nPublic key path: {public_key_path}")
if os.path.exists(public_key_path):
    print(f"✓ Public key file exists")
    with open(public_key_path, 'r') as f:
        content = f.read()
        if '-----BEGIN' in content and '-----END' in content:
            print(f"✓ Public key format looks valid")
        else:
            print(f"✗ Public key format looks invalid")
else:
    print(f"✗ Public key file NOT FOUND")
    all_set = False

if not all_set:
    print("\n❌ ERROR: Key files are missing or invalid!")
    exit(1)

# Test token generation
print("\n3. TOKEN GENERATION TEST:")
print("-" * 80)

try:
    from viyonapay_service import viyonapay_service
    
    print("Attempting to generate token for JAHARVIR variant...")
    token = viyonapay_service.generate_access_token(variant='JAHARVIR')
    
    if token:
        print(f"✅ SUCCESS! Token generated: {token[:30]}...")
        print(f"   Token length: {len(token)}")
    else:
        print(f"❌ FAILED! Token generation returned None")
        print("\nCheck the logs above for detailed error messages")
        
except Exception as e:
    print(f"❌ EXCEPTION: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*80)
