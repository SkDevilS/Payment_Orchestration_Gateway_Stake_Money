"""
Debug Viyonapay Jaharvir Token Generation
Shows detailed request/response for troubleshooting
"""

import requests
import json
import os
import base64
import uuid
from datetime import datetime
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding as asym_padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.backends import default_backend
from Crypto.Signature import pkcs1_15
from Crypto.Hash import SHA256
from Crypto.PublicKey import RSA as CryptoRSA
from config import Config

print("="*80)
print("VIYONAPAY JAHARVIR TOKEN GENERATION DEBUG")
print("="*80)

# Load credentials
base_url = Config.VIYONAPAY_BASE_URL
client_id = Config.VIYONAPAY_JAHARVIR_CLIENT_ID
client_secret = Config.VIYONAPAY_JAHARVIR_CLIENT_SECRET
api_key = Config.VIYONAPAY_JAHARVIR_API_KEY

print(f"\n1. CREDENTIALS:")
print(f"   Base URL: {base_url}")
print(f"   Client ID: {client_id}")
print(f"   Client Secret: {client_secret[:10]}... (length: {len(client_secret)})")
print(f"   API Key: {api_key[:10]}... (length: {len(api_key)})")

# Load keys
print(f"\n2. LOADING RSA KEYS:")
try:
    # Load private key (for signing)
    with open(Config.VIYONAPAY_JAHARVIR_CLIENT_PRIVATE_KEY_PATH, 'rb') as f:
        private_key_data = f.read()
    client_private_key = CryptoRSA.import_key(private_key_data)
    print(f"   ✓ Private key loaded (for signing)")
    
    # Load public key (for encryption)
    with open(Config.VIYONAPAY_JAHARVIR_SERVER_PUBLIC_KEY_PATH, 'rb') as f:
        public_key_data = f.read()
    server_public_key = serialization.load_pem_public_key(public_key_data, backend=default_backend())
    print(f"   ✓ Public key loaded (for encryption)")
except Exception as e:
    print(f"   ✗ Error loading keys: {e}")
    exit(1)

# Generate session key
print(f"\n3. GENERATING SESSION KEY:")
session_key = os.urandom(32)
print(f"   Session key (hex): {session_key.hex()}")

# Encrypt session key
print(f"\n4. ENCRYPTING SESSION KEY:")
try:
    encrypted_key = server_public_key.encrypt(
        session_key,
        asym_padding.OAEP(
            mgf=asym_padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    encrypted_session_key = base64.b64encode(encrypted_key).decode('utf-8')
    print(f"   ✓ Session key encrypted")
    print(f"   Encrypted (base64): {encrypted_session_key[:50]}...")
except Exception as e:
    print(f"   ✗ Error: {e}")
    exit(1)

# Prepare data to encrypt
print(f"\n5. PREPARING DATA TO ENCRYPT:")
data_to_encrypt = {
    'client_secret': client_secret,
    'scopes': ['PAYMENT_GATEWAY']
}
print(f"   Data: {json.dumps(data_to_encrypt, indent=2)}")

# Generate request ID and timestamp
request_id = str(uuid.uuid4())
timestamp = int(datetime.now().timestamp())

print(f"\n6. REQUEST METADATA:")
print(f"   Request ID: {request_id}")
print(f"   Timestamp: {timestamp}")

# Prepare AAD
aad = {
    'client_id': client_id,
    'request_id': request_id,
    'timestamp': timestamp
}
print(f"   AAD: {json.dumps(aad, indent=2)}")

# Encrypt data
print(f"\n7. ENCRYPTING DATA WITH AES-GCM:")
try:
    # Convert data to JSON (no spaces)
    plaintext = json.dumps(data_to_encrypt, separators=(',', ':')).encode('utf-8')
    print(f"   Plaintext JSON: {plaintext.decode('utf-8')}")
    
    # Convert AAD to canonical JSON (sorted keys, no spaces)
    aad_json = json.dumps(aad, separators=(',', ':'), sort_keys=True)
    aad_bytes = aad_json.encode('utf-8')
    print(f"   AAD JSON (canonical): {aad_json}")
    
    # Generate random 12-byte nonce
    nonce = os.urandom(12)
    print(f"   Nonce (hex): {nonce.hex()}")
    
    # Create AES-GCM cipher
    aesgcm = AESGCM(session_key)
    
    # Encrypt data
    ciphertext = aesgcm.encrypt(nonce, plaintext, aad_bytes)
    
    # Combine: nonce + ciphertext
    encrypted_data = nonce + ciphertext
    encrypted_data_b64 = base64.b64encode(encrypted_data).decode('utf-8')
    
    print(f"   ✓ Data encrypted")
    print(f"   Encrypted (base64): {encrypted_data_b64[:50]}...")
except Exception as e:
    print(f"   ✗ Error: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

# Prepare request body
print(f"\n8. PREPARING REQUEST BODY:")
request_body = {
    'client_id': client_id,
    'request_id': request_id,
    'timestamp': timestamp,
    'encrypted_data': encrypted_data_b64,
    'encrypted_session_key': encrypted_session_key
}
print(f"   Request body keys: {list(request_body.keys())}")

# Generate signature
print(f"\n9. GENERATING SIGNATURE:")
try:
    # Convert to canonical JSON
    json_data = json.dumps(request_body, separators=(',', ':'), sort_keys=True)
    print(f"   Canonical JSON (first 200 chars): {json_data[:200]}...")
    
    # Create SHA-256 hash
    hash_obj = SHA256.new(json_data.encode('utf-8'))
    print(f"   SHA-256 hash: {hash_obj.hexdigest()}")
    
    # Sign with private key
    signature = pkcs1_15.new(client_private_key).sign(hash_obj)
    signature_b64 = base64.b64encode(signature).decode('utf-8')
    
    print(f"   ✓ Signature generated")
    print(f"   Signature (base64): {signature_b64[:50]}...")
except Exception as e:
    print(f"   ✗ Error: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

# Prepare headers
print(f"\n10. PREPARING HEADERS:")
headers = {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
    'X-SIGNATURE': signature_b64,
    'X-API-TYPE': 'PAYMENT_GATEWAY',
    'X-Request-ID': request_id
}
for key, value in headers.items():
    if len(value) > 50:
        print(f"   {key}: {value[:50]}...")
    else:
        print(f"   {key}: {value}")

# Send request
url = f"{base_url}/v1/auth/token"
print(f"\n11. SENDING REQUEST:")
print(f"   URL: {url}")
print(f"   Method: POST")

try:
    response = requests.post(url, json=request_body, headers=headers, timeout=30)
    
    print(f"\n12. RESPONSE:")
    print(f"   Status Code: {response.status_code}")
    print(f"   Headers: {dict(response.headers)}")
    print(f"   Body: {response.text}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n   ✓ SUCCESS!")
        print(f"   Response JSON: {json.dumps(result, indent=2)}")
    else:
        print(f"\n   ✗ FAILED!")
        try:
            error_json = response.json()
            print(f"   Error JSON: {json.dumps(error_json, indent=2)}")
        except:
            print(f"   Error text: {response.text}")
            
except Exception as e:
    print(f"\n   ✗ EXCEPTION: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*80)
print("TROUBLESHOOTING TIPS:")
print("="*80)
print("1. If 'Invalid client request': Check CLIENT_ID and CLIENT_SECRET are correct")
print("2. If signature error: Verify the private key matches the CLIENT_ID")
print("3. If encryption error: Verify the public key is from Viyonapay Jaharvir")
print("4. Contact Viyonapay Jaharvir support with the request details above")
print("="*80)
