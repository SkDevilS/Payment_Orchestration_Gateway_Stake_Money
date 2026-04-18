"""
VIYONAPAY Payment Gateway Integration Service
Handles payin transactions through VIYONAPAY with end-to-end encryption

Security Features:
- RSA-OAEP for session key encryption
- AES-GCM for data encryption/decryption
- Digital signatures for request integrity
- JWT token management (30-minute expiry)
- Singleton pattern with shared token cache to prevent token invalidation
"""

import requests
import json
import os
import base64
import hashlib
import uuid
import threading
from datetime import datetime, timedelta
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding as asym_padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.backends import default_backend
from Crypto.Signature import pkcs1_15
from Crypto.Hash import SHA256
from Crypto.PublicKey import RSA as CryptoRSA
from config import Config
from database import get_db_connection

class ViyonapayService:
    """
    Singleton service for VIYONAPAY integration.
    
    IMPORTANT: Viyonapay tokens are valid for 30 minutes, but generating a new token
    invalidates ALL previous tokens immediately. This singleton ensures only ONE token
    is active across the entire application.
    """
    
    _instance = None
    _lock = threading.Lock()
    
    # Class-level token storage (shared across all instances)
    # Separate tokens for each variant (Grosmart and Jaharvir)
    _access_tokens = {'GROSMART': None, 'JAHARVIR': None}
    _token_expiries = {'GROSMART': None, 'JAHARVIR': None}
    _token_lock = threading.Lock()
    
    def __new__(cls):
        """Ensure only one instance exists (singleton pattern)"""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(ViyonapayService, cls).__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """Initialize service (only runs once due to singleton)"""
        if self._initialized:
            return
            
        self.base_url = Config.VIYONAPAY_BASE_URL  # https://core.viyonapay.com
        
        # Store credentials for both Grosmart and Jaharvir
        self.credentials = {
            'GROSMART': {
                'client_id': Config.VIYONAPAY_CLIENT_ID,
                'client_secret': Config.VIYONAPAY_CLIENT_SECRET,
                'api_key': Config.VIYONAPAY_API_KEY,
                'vpa': Config.VIYONAPAY_VPA,
                'client_private_key': self._load_private_key(Config.VIYONAPAY_CLIENT_PRIVATE_KEY_PATH),
                'server_public_key': self._load_public_key(Config.VIYONAPAY_SERVER_PUBLIC_KEY_PATH),
                'txn_prefix': 'VY_GROS'
            },
            'JAHARVIR': {
                'client_id': Config.VIYONAPAY_JAHARVIR_CLIENT_ID,
                'client_secret': Config.VIYONAPAY_JAHARVIR_CLIENT_SECRET,
                'api_key': Config.VIYONAPAY_JAHARVIR_API_KEY,
                'vpa': Config.VIYONAPAY_JAHARVIR_VPA,
                'client_private_key': self._load_private_key(Config.VIYONAPAY_JAHARVIR_CLIENT_PRIVATE_KEY_PATH),
                'server_public_key': self._load_public_key(Config.VIYONAPAY_JAHARVIR_SERVER_PUBLIC_KEY_PATH),
                'txn_prefix': 'VY_JHA'
            }
        }
        
        # Default to Grosmart for backward compatibility
        self.current_variant = 'GROSMART'
        
        self._initialized = True
        
        print(f"🔐 VIYONAPAY Service Initialized (Singleton)")
        print(f"  Base URL: {self.base_url}")
        print(f"  Variants: GROSMART, JAHARVIR")
    
    def _get_credentials(self, variant='GROSMART'):
        """Get credentials for the specified variant"""
        return self.credentials.get(variant, self.credentials['GROSMART'])
    
    def _load_private_key(self, key_path):
        """Load client's RSA private key from file (for signing with PyCryptodome)"""
        try:
            with open(key_path, 'rb') as f:
                key_data = f.read()
            return CryptoRSA.import_key(key_data)
        except Exception as e:
            print(f"❌ Failed to load client private key: {e}")
            return None
    
    def _load_public_key(self, key_path):
        """Load server's RSA public key from file (for encryption with cryptography)"""
        try:
            with open(key_path, 'rb') as f:
                key_data = f.read()
            return serialization.load_pem_public_key(key_data, backend=default_backend())
        except Exception as e:
            print(f"❌ Failed to load server public key: {e}")
            return None
    
    def _generate_session_key(self):
        """Generate random 256-bit AES session key"""
        return os.urandom(32)  # 32 bytes = 256 bits
    
    def _encrypt_session_key(self, session_key, variant='GROSMART'):
        """Encrypt session key using server's RSA public key with RSA-OAEP"""
        try:
            creds = self._get_credentials(variant)
            server_public_key = creds['server_public_key']
            
            encrypted_key = server_public_key.encrypt(
                session_key,
                asym_padding.OAEP(
                    mgf=asym_padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )
            return base64.b64encode(encrypted_key).decode('utf-8')
        except Exception as e:
            print(f"❌ Session key encryption error: {e}")
            return None
    
    def _encrypt_data(self, data_dict, session_key, aad_dict):
        """
        Encrypt data using AES-GCM with session key and AAD
        
        Args:
            data_dict: Dictionary to encrypt
            session_key: AES session key (32 bytes)
            aad_dict: Additional Authenticated Data dictionary
        
        Returns:
            Base64-encoded encrypted data
        """
        try:
            # Convert data to JSON (no spaces) - MUST match test script exactly
            plaintext = json.dumps(data_dict, separators=(',', ':')).encode('utf-8')
            
            # Convert AAD to canonical JSON (sorted keys, no spaces) - MUST match test script exactly
            aad_json = json.dumps(aad_dict, separators=(',', ':'), sort_keys=True)
            aad_bytes = aad_json.encode('utf-8')
            
            # Generate random 12-byte nonce for AES-GCM
            nonce = os.urandom(12)
            
            # Create AES-GCM cipher using cryptography library (SAME as test script)
            aesgcm = AESGCM(session_key)
            
            # Encrypt data (this includes the tag automatically)
            ciphertext = aesgcm.encrypt(nonce, plaintext, aad_bytes)
            
            # Combine: nonce + ciphertext (ciphertext already includes tag)
            encrypted_data = nonce + ciphertext
            
            return base64.b64encode(encrypted_data).decode('utf-8')
        except Exception as e:
            print(f"❌ Data encryption error: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _decrypt_data(self, encrypted_b64, session_key, aad_dict):
        """
        Decrypt data using AES-GCM with session key and AAD
        
        Args:
            encrypted_b64: Base64-encoded encrypted data
            session_key: AES session key (32 bytes)
            aad_dict: Additional Authenticated Data dictionary
        
        Returns:
            Decrypted dictionary
        """
        try:
            # Decode base64
            encrypted_data = base64.b64decode(encrypted_b64)
            
            # Extract components (nonce is first 12 bytes, rest is ciphertext+tag)
            nonce = encrypted_data[:12]
            ciphertext = encrypted_data[12:]
            
            # Convert AAD to canonical JSON (sorted keys, no spaces)
            aad_json = json.dumps(aad_dict, separators=(',', ':'), sort_keys=True)
            aad_bytes = aad_json.encode('utf-8')
            
            # Create AES-GCM cipher using cryptography library
            aesgcm = AESGCM(session_key)
            
            # Decrypt and verify (automatically verifies tag)
            plaintext = aesgcm.decrypt(nonce, ciphertext, aad_bytes)
            
            return json.loads(plaintext.decode('utf-8'))
        except Exception as e:
            print(f"❌ Data decryption error: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _sign_request(self, request_body, variant='GROSMART'):
        """
        Generate digital signature of request body using client's private key
        
        Args:
            request_body: Dictionary to sign
            variant: 'GROSMART' or 'JAHARVIR'
        
        Returns:
            Base64-encoded signature
        """
        try:
            creds = self._get_credentials(variant)
            client_private_key = creds['client_private_key']
            
            # Convert to canonical JSON
            json_data = json.dumps(request_body, separators=(',', ':'), sort_keys=True)
            
            # Create SHA-256 hash
            hash_obj = SHA256.new(json_data.encode('utf-8'))
            
            # Sign with private key
            signature = pkcs1_15.new(client_private_key).sign(hash_obj)
            
            return base64.b64encode(signature).decode('utf-8')
        except Exception as e:
            print(f"❌ Signature generation error: {e}")
            return None
    
    def generate_access_token(self, variant='GROSMART', force_refresh=False):
        """
        Generate JWT access token from VIYONAPAY
        POST /v1/auth/token
        
        CRITICAL: Viyonapay tokens are valid for 30 minutes, but generating a new token
        invalidates ALL previous tokens immediately. This method uses thread-safe locking
        to ensure only ONE token generation happens at a time across the entire application.
        
        Args:
            variant: 'GROSMART' or 'JAHARVIR' - determines which credentials to use
            force_refresh: Force token refresh even if cached token is valid
        
        Returns:
            Access token string or None
        """
        try:
            creds = self._get_credentials(variant)
            
            # Thread-safe token check and generation
            with self._token_lock:
                # Check if token is still valid (unless force refresh)
                if not force_refresh and self._access_tokens[variant] and self._token_expiries[variant]:
                    if datetime.now() < self._token_expiries[variant]:
                        remaining_seconds = (self._token_expiries[variant] - datetime.now()).seconds
                        print(f"✓ Using cached {variant} access token (expires in {remaining_seconds}s)")
                        return self._access_tokens[variant]
                
                print(f"🔑 Generating new VIYONAPAY {variant} access token (this will invalidate any existing tokens)...")
            
                url = f"{self.base_url}/v1/auth/token"
                
                # Generate unique request ID
                request_id = str(uuid.uuid4())
                timestamp = int(datetime.now().timestamp())
                
                # Generate session key
                session_key = self._generate_session_key()
                
                # Encrypt session key with server's public key
                encrypted_session_key = self._encrypt_session_key(session_key, variant)
                if not encrypted_session_key:
                    return None
                
                # Prepare data to encrypt
                data_to_encrypt = {
                    'client_secret': creds['client_secret'],
                    'scopes': ['PAYMENT_GATEWAY']
                }
                
                # Prepare AAD
                aad = {
                    'client_id': creds['client_id'],
                    'request_id': request_id,
                    'timestamp': timestamp
                }
                
                # Encrypt data
                encrypted_data = self._encrypt_data(data_to_encrypt, session_key, aad)
                if not encrypted_data:
                    return None
                
                # Prepare request body
                request_body = {
                    'client_id': creds['client_id'],
                    'request_id': request_id,
                    'timestamp': timestamp,
                    'encrypted_data': encrypted_data,
                    'encrypted_session_key': encrypted_session_key
                }
                
                # Generate signature
                signature = self._sign_request(request_body, variant)
                if not signature:
                    return None
                
                # Prepare headers
                headers = {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json',
                    'X-SIGNATURE': signature,
                    'X-API-TYPE': 'PAYMENT_GATEWAY',
                    'X-Request-ID': request_id
                }
                
                print(f"📤 Token request to: {url}")
                
                # Send request
                response = requests.post(url, json=request_body, headers=headers, timeout=30)
                
                print(f"📥 Token response status: {response.status_code}")
                
                if response.status_code != 200:
                    print(f"❌ Token generation failed: {response.text}")
                    return None
                
                result = response.json()
                
                # Check if response is encrypted
                if result.get('response_status') == 1 and 'encrypted_data' in result:
                    # Decrypt response
                    decrypted = self._decrypt_data(result['encrypted_data'], session_key, aad)
                    if not decrypted:
                        return None
                    
                    # Extract access token and store at CLASS level (shared across all instances)
                    self._access_tokens[variant] = decrypted.get('data', {}).get('access_token')
                    expires_in = decrypted.get('data', {}).get('expires_in', 1800)
                    
                    # Set expiry time (subtract 60 seconds for safety)
                    self._token_expiries[variant] = datetime.now() + timedelta(seconds=expires_in - 60)
                    
                    print(f"✅ {variant} Access token generated successfully")
                    print(f"  Token: {self._access_tokens[variant][:20]}...")
                    print(f"  Expires in: {expires_in} seconds")
                    print(f"  ⚠️  All previous {variant} tokens are now INVALID")
                    
                    return self._access_tokens[variant]
                else:
                    print(f"❌ Unexpected token response: {result}")
                    return None
                
        except Exception as e:
            print(f"❌ Token generation error: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def calculate_charges(self, amount, scheme_id):
        """Calculate charges based on scheme"""
        try:
            conn = get_db_connection()
            if not conn:
                return None, None, None
            
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT charge_value, charge_type
                    FROM commercial_charges
                    WHERE scheme_id = %s 
                    AND service_type = 'PAYIN'
                    AND %s BETWEEN min_amount AND max_amount
                    ORDER BY min_amount DESC
                    LIMIT 1
                """, (scheme_id, amount))
                
                charge_config = cursor.fetchone()
                
                if not charge_config:
                    return 0.00, amount, 'FIXED'
                
                charge_type = charge_config['charge_type']
                charge_value = float(charge_config['charge_value'])
                
                if charge_type == 'PERCENTAGE':
                    charge_amount = (amount * charge_value) / 100
                else:
                    charge_amount = charge_value
                
                net_amount = amount - charge_amount
                
                return round(charge_amount, 2), round(net_amount, 2), charge_type
                
        except Exception as e:
            print(f"Calculate charges error: {e}")
            return None, None, None
        finally:
            if conn:
                conn.close()
    
    def create_payin_order(self, merchant_id, order_data, variant='GROSMART'):
        """
        Create payment intent via VIYONAPAY
        POST /v1/payin/create_intent
        
        Args:
            merchant_id: Merchant ID
            order_data: Order data dictionary
            variant: 'GROSMART' or 'JAHARVIR' - determines which credentials to use
        
        order_data should contain:
        - amount
        - orderid
        - payee_fname
        - payee_mobile
        - payee_email
        - payinType (optional, defaults to ['paymentGateway'])
        - vpa (required if payinType is ['upiMasterMerchant'])
        """
        try:
            creds = self._get_credentials(variant)
            
            conn = get_db_connection()
            if not conn:
                return {'success': False, 'message': 'Database connection failed'}
            
            with conn.cursor() as cursor:
                # Get merchant details
                cursor.execute("""
                    SELECT merchant_id, full_name, email, scheme_id, is_active
                    FROM merchants
                    WHERE merchant_id = %s
                """, (merchant_id,))
                
                merchant = cursor.fetchone()
                
                if not merchant:
                    return {'success': False, 'message': 'Merchant not found'}
                
                if not merchant['is_active']:
                    return {'success': False, 'message': 'Merchant account is inactive'}
                
                # Validate amount
                amount = float(order_data.get('amount', 0))
                if amount <= 0:
                    return {'success': False, 'message': 'Invalid amount'}
                
                # Calculate charges
                charge_amount, net_amount, charge_type = self.calculate_charges(
                    amount, merchant['scheme_id']
                )
                
                if charge_amount is None:
                    return {'success': False, 'message': 'Failed to calculate charges'}
                
                # Generate transaction ID with variant-specific prefix
                txn_id = f"{creds['txn_prefix']}_{merchant_id}_{order_data.get('orderid')}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
                
                # Get access token for the specific variant
                token = self.generate_access_token(variant)
                if not token:
                    return {'success': False, 'message': 'Failed to generate access token'}
                
                # Prepare customer details
                firstname = order_data.get('payee_fname', '')
                lastname = order_data.get('payee_lname', '')
                customer_name = f"{firstname} {lastname}".strip()
                customer_email = order_data.get('payee_email', '')
                customer_phone = order_data.get('payee_mobile', '')
                
                # Validate required fields
                if not customer_phone or len(customer_phone) != 10:
                    return {'success': False, 'message': 'Valid 10-digit mobile number is required'}
                
                if not customer_email or '@' not in customer_email:
                    return {'success': False, 'message': 'Valid email address is required'}
                
                # Generate unique request ID
                request_id = str(uuid.uuid4())
                timestamp = int(datetime.now().timestamp())
                
                # Generate session key
                session_key = self._generate_session_key()
                
                # Encrypt session key
                encrypted_session_key = self._encrypt_session_key(session_key, variant)
                if not encrypted_session_key:
                    return {'success': False, 'message': 'Failed to encrypt session key'}
                
                # Prepare payment intent data
                # Use upiMasterMerchant mode with VPA
                intent_data = {
                    'orderId': order_data.get('orderid'),
                    'amount': str(amount),
                    'currency': 'INR',
                    'name': customer_name,
                    'email': customer_email,
                    'phone': customer_phone,
                    'payinType': 'upiMasterMerchant',
                    'note': order_data.get('productinfo', 'Payment'),
                    'vpa': creds['vpa']
                }
                
                # Prepare AAD
                aad = {
                    'client_id': creds['client_id'],
                    'request_id': request_id,
                    'timestamp': timestamp
                }
                
                # Encrypt intent data
                encrypted_data = self._encrypt_data(intent_data, session_key, aad)
                if not encrypted_data:
                    return {'success': False, 'message': 'Failed to encrypt payment data'}
                
                # Prepare request body
                request_body = {
                    'client_id': creds['client_id'],
                    'request_id': request_id,
                    'timestamp': timestamp,
                    'encrypted_data': encrypted_data,
                    'encrypted_session_key': encrypted_session_key
                }
                
                # Generate signature
                signature = self._sign_request(request_body, variant)
                if not signature:
                    return {'success': False, 'message': 'Failed to generate signature'}
                
                # Prepare headers
                headers = {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json',
                    'X-API-KEY': creds['api_key'],
                    'Authorization': f'Bearer {token}',
                    'X-SIGNATURE': signature,
                    'X-Request-ID': request_id
                }
                
                url = f"{self.base_url}/v1/payin/create_intent"
                
                print(f"📤 Creating payment intent ({variant}): {url}")
                print(f"📦 Order ID: {order_data.get('orderid')}")
                print(f"💰 Amount: ₹{amount}")
                
                # Send request with automatic retry on 401
                max_retries = 1
                for attempt in range(max_retries + 1):
                    response = requests.post(url, json=request_body, headers=headers, timeout=30)
                    
                    print(f"📥 Response status: {response.status_code}")
                    
                    # If 401 and first attempt, refresh token and retry
                    if response.status_code == 401 and attempt == 0:
                        print(f"⚠️  Token rejected (401), refreshing token and retrying...")
                        token = self.generate_access_token(variant, force_refresh=True)
                        if not token:
                            return {'success': False, 'message': 'Failed to refresh access token'}
                        
                        # Update Authorization header with new token
                        headers['Authorization'] = f'Bearer {token}'
                        continue
                    
                    # Break on success or non-401 error
                    break
                
                # Parse response (ViyonaPay returns encrypted errors even with 400 status)
                try:
                    result = response.json()
                except:
                    print(f"❌ Failed to parse response: {response.text}")
                    return {'success': False, 'message': f'API error: {response.text}'}
                
                # Check for error response (responseStatus: 0 means error, 1 means success)
                # But ViyonaPay may return 400 status with encrypted error data
                if response.status_code != 200 or result.get('responseStatus') == 0 or result.get('response_status') == 0:
                    # Try to decrypt error if encrypted_data is present
                    if 'encrypted_data' in result:
                        decrypted = self._decrypt_data(result['encrypted_data'], session_key, aad)
                        if decrypted:
                            error_msg = decrypted.get('result', decrypted.get('message', 'Payment intent creation failed'))
                            print(f"❌ ViyonaPay Error (decrypted): {error_msg}")
                        else:
                            error_msg = 'Failed to decrypt error response'
                            print(f"❌ {error_msg}")
                    else:
                        error_msg = result.get('result', result.get('message', 'Payment intent creation failed'))
                        print(f"❌ ViyonaPay Error: {error_msg}")
                    
                    return {'success': False, 'message': error_msg}
                
                # Check if response is encrypted (success response)
                if 'encrypted_data' in result:
                    # Decrypt response
                    decrypted = self._decrypt_data(result['encrypted_data'], session_key, aad)
                    if not decrypted:
                        return {'success': False, 'message': 'Failed to decrypt response'}
                    
                    # Handle both response formats
                    response_body = decrypted.get('response_body', decrypted)
                    
                    # Extract payment details (handle both formats)
                    payment_intent_id = response_body.get('payment_intent_id') or response_body.get('paymentRefNumber')
                    payment_url = response_body.get('payment_url') or response_body.get('upiIntentUrl')
                    status = response_body.get('status', 'PENDING')
                    
                    # Insert transaction into database
                    # Extract callback_url from order_data if provided
                    # Support both 'callback_url' and 'callbackurl' formats
                    callback_url = order_data.get('callback_url') or order_data.get('callbackurl', '')
                    
                    # Determine pg_partner based on variant
                    pg_partner = f'VIYONAPAY_{variant}' if variant == 'JAHARVIR' else 'VIYONAPAY'
                    
                    cursor.execute("""
                        INSERT INTO payin_transactions (
                            txn_id, merchant_id, order_id, amount, charge_amount,
                            net_amount, charge_type, status, pg_partner, pg_txn_id,
                            payee_name, payee_email, payee_mobile,
                            product_info, payment_url, callback_url, created_at, updated_at
                        ) VALUES (
                            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW()
                        )
                    """, (
                        txn_id,
                        merchant_id,
                        order_data.get('orderid'),
                        amount,
                        charge_amount,
                        net_amount,
                        charge_type,
                        'INITIATED',
                        pg_partner,
                        payment_intent_id,
                        customer_name,
                        customer_email,
                        customer_phone,
                        order_data.get('productinfo', 'Payment'),
                        payment_url,
                        callback_url
                    ))
                    
                    conn.commit()
                    
                    print(f"✅ Payment intent created successfully ({variant})")
                    print(f"  Intent ID: {payment_intent_id}")
                    print(f"  Payment URL: {payment_url}")
                    
                    return {
                        'success': True,
                        'txn_id': txn_id,
                        'order_id': order_data.get('orderid'),
                        'amount': amount,
                        'charge_amount': charge_amount,
                        'net_amount': net_amount,
                        'payment_intent_id': payment_intent_id,
                        'payment_url': payment_url,
                        'payment_link': payment_url,
                        'status': status,
                        'pg_partner': pg_partner
                    }
                else:
                    error_msg = result.get('result', 'Payment intent creation failed')
                    print(f"❌ Error: {error_msg}")
                    return {'success': False, 'message': error_msg}
                    
        except Exception as e:
            print(f"❌ Create payment intent error: {e}")
            import traceback
            traceback.print_exc()
            return {'success': False, 'message': f'Internal error: {str(e)}'}
        finally:
            if conn:
                conn.close()
    
    def check_payment_status(self, order_id, variant='GROSMART'):
        """
        Check payment status via VIYONAPAY
        POST /v1/payin/status_check
        
        Args:
            order_id: Merchant order ID
            variant: 'GROSMART' or 'JAHARVIR' - determines which credentials to use
        
        Returns:
            Status information dictionary
        """
        try:
            creds = self._get_credentials(variant)
            
            print(f"🔍 Checking payment status for order: {order_id} ({variant})")
            
            # Get access token for the specific variant
            token = self.generate_access_token(variant)
            if not token:
                return {'success': False, 'message': 'Failed to generate access token'}
            
            # Generate unique request ID
            request_id = str(uuid.uuid4())
            timestamp = int(datetime.now().timestamp())
            
            # Generate session key
            session_key = self._generate_session_key()
            
            # Encrypt session key
            encrypted_session_key = self._encrypt_session_key(session_key, variant)
            if not encrypted_session_key:
                return {'success': False, 'message': 'Failed to encrypt session key'}
            
            # Prepare status check data
            status_data = {
                'order_id': order_id
            }
            
            # Prepare AAD
            aad = {
                'client_id': creds['client_id'],
                'request_id': request_id,
                'timestamp': timestamp
            }
            
            # Encrypt status data
            encrypted_data = self._encrypt_data(status_data, session_key, aad)
            if not encrypted_data:
                return {'success': False, 'message': 'Failed to encrypt status data'}
            
            # Prepare request body
            request_body = {
                'client_id': creds['client_id'],
                'request_id': request_id,
                'timestamp': timestamp,
                'encrypted_data': encrypted_data,
                'encrypted_session_key': encrypted_session_key
            }
            
            # Generate signature
            signature = self._sign_request(request_body, variant)
            if not signature:
                return {'success': False, 'message': 'Failed to generate signature'}
            
            # Prepare headers
            headers = {
                'Content-Type': 'application/json',
                'Accept': 'application/json',
                'X-API-KEY': creds['api_key'],
                'Authorization': f'Bearer {token}',
                'X-SIGNATURE': signature,
                'X-Request-ID': request_id
            }
            
            url = f"{self.base_url}/v1/payin/status_check"
            
            # Send request with automatic retry on 401
            max_retries = 1
            for attempt in range(max_retries + 1):
                response = requests.post(url, json=request_body, headers=headers, timeout=30)
                
                print(f"📥 Status response: {response.status_code}")
                
                # If 401 and first attempt, refresh token and retry
                if response.status_code == 401 and attempt == 0:
                    print(f"⚠️  Token rejected (401), refreshing token and retrying...")
                    token = self.generate_access_token(variant, force_refresh=True)
                    if not token:
                        return {'success': False, 'message': 'Failed to refresh access token'}
                    
                    # Update Authorization header with new token
                    headers['Authorization'] = f'Bearer {token}'
                    continue
                
                # Break on success or non-401 error
                break
            
            if response.status_code != 200:
                return {'success': False, 'message': f'API error: {response.text}'}
            
            result = response.json()
            
            # Check if response is encrypted
            if result.get('response_status') == 1 and 'encrypted_data' in result:
                # Decrypt response
                decrypted = self._decrypt_data(result['encrypted_data'], session_key, aad)
                if not decrypted:
                    return {'success': False, 'message': 'Failed to decrypt response'}
                
                status_result = decrypted.get('result', {})
                
                return {
                    'success': True,
                    'status': status_result.get('status'),
                    'transaction_id': status_result.get('transaction_id'),
                    'payment_mode': status_result.get('payment_mode'),
                    'order_id': status_result.get('order_id'),
                    'amount': status_result.get('amount'),
                    'bank_reference_number': status_result.get('bank_reference_number'),
                    'message': status_result.get('message')
                }
            else:
                error_msg = result.get('result', 'Status check failed')
                return {'success': False, 'message': error_msg}
                
        except Exception as e:
            print(f"❌ Status check error: {e}")
            import traceback
            traceback.print_exc()
            return {'success': False, 'message': f'Error: {str(e)}'}

# Create singleton instance
viyonapay_service = ViyonapayService()
