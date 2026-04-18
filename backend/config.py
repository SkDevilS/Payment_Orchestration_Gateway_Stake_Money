import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Database Configuration
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    DB_NAME = os.getenv('DB_NAME', 'moneyone_db')
    
    # JWT Configuration
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'your-super-secret-jwt-key')
    JWT_ACCESS_TOKEN_EXPIRES = 3600  # 1 hour (longer than 15 min session timeout)
    
    # PayU Configuration
    PAYU_MERCHANT_KEY = os.getenv('PAYU_MERCHANT_KEY', '')
    PAYU_MERCHANT_SALT = os.getenv('PAYU_MERCHANT_SALT', '')
    PAYU_BASE_URL = os.getenv('PAYU_BASE_URL', 'https://secure.payu.in')
    PAYU_TEST_MODE = os.getenv('PAYU_TEST_MODE', 'True') == 'True'
    
    # PayU Payout Configuration
    PAYU_PAYOUT_CLIENT_ID = os.getenv('PAYU_PAYOUT_CLIENT_ID', '')
    PAYU_PAYOUT_USERNAME = os.getenv('PAYU_PAYOUT_USERNAME', '')
    PAYU_PAYOUT_PASSWORD = os.getenv('PAYU_PAYOUT_PASSWORD', '')
    PAYU_PAYOUT_MERCHANT_ID = os.getenv('PAYU_PAYOUT_MERCHANT_ID', '')
    PAYU_PAYOUT_BASE_URL = os.getenv('PAYU_PAYOUT_BASE_URL', 'https://uatoneapi.payu.in')
    PAYU_PAYOUT_AUTH_URL = os.getenv('PAYU_PAYOUT_AUTH_URL', 'https://uat-accounts.payu.in')
    
    # Mudrape Configuration (Updated 2026)
    MUDRAPE_BASE_URL = os.getenv('MUDRAPE_BASE_URL', 'https://agentmudrape.com')
    MUDRAPE_USER_ID = os.getenv('MUDRAPE_USER_ID', '')
    MUDRAPE_API_KEY = os.getenv('MUDRAPE_API_KEY', '')
    MUDRAPE_API_SECRET = os.getenv('MUDRAPE_API_SECRET', '')
    
    # PayTouch Configuration
    PAYTOUCH_BASE_URL = os.getenv('PAYTOUCH_BASE_URL', 'https://dashboard.shreefintechsolutions.com')
    PAYTOUCH_TOKEN = os.getenv('PAYTOUCH_TOKEN', 'ON2gMaaJaIJG2HIyE3I7M9EwnmeKvE')
    
    # PayTouch2 Configuration (New Integration with Different Keys)
    PAYTOUCH2_BASE_URL = os.getenv('PAYTOUCH2_BASE_URL', 'https://dashboard.shreefintechsolutions.com')
    PAYTOUCH2_TOKEN = os.getenv('PAYTOUCH2_TOKEN', 'NEW_TOKEN_FROM_PAYTOUCH_DASHBOARD')
    
    # PayTouch3_Barringer Configuration (New Integration with Different Keys)
    PAYTOUCH3_BASE_URL = os.getenv('PAYTOUCH3_BASE_URL', 'https://dashboard.shreefintechsolutions.com')
    PAYTOUCH3_TOKEN = os.getenv('PAYTOUCH3_TOKEN', 'PAYTOUCH3_BARRINGER_TOKEN_HERE')
    
    # Airpay Configuration
    AIRPAY_BASE_URL = os.getenv('AIRPAY_BASE_URL', 'https://kraken.airpay.co.in')
    AIRPAY_CLIENT_ID = os.getenv('AIRPAY_CLIENT_ID', '')
    AIRPAY_CLIENT_SECRET = os.getenv('AIRPAY_CLIENT_SECRET', '')
    AIRPAY_MERCHANT_ID = os.getenv('AIRPAY_MERCHANT_ID', '')
    AIRPAY_USERNAME = os.getenv('AIRPAY_USERNAME', '')
    AIRPAY_PASSWORD = os.getenv('AIRPAY_PASSWORD', '')
    AIRPAY_ENCRYPTION_KEY = os.getenv('AIRPAY_ENCRYPTION_KEY', '')
    AIRPAY_SECRET = os.getenv('AIRPAY_SECRET', os.getenv('AIRPAY_CLIENT_SECRET', ''))  # Default to client_secret if not provided
    
    # Paytouchpayin Configuration (QR PAYIN API - Updated 2026)
    PAYTOUCHPAYIN_BASE_URL = os.getenv('PAYTOUCHPAYIN_BASE_URL', 'https://dashboard.shreefintechsolutions.com')
    PAYTOUCHPAYIN_TOKEN = os.getenv('PAYTOUCHPAYIN_TOKEN', 'izrfvcnddMzlf5B142yDH4PDkkoDUMPP')
    
    # Rang Configuration
    RANG_BASE_URL = os.getenv('RANG_BASE_URL', 'https://api.rangriwaz.in')
    RANG_SECRET_KEY = os.getenv('RANG_SECRET_KEY', 'OJYMJ8M3B9SV18DK')
    RANG_MID = os.getenv('RANG_MID', 'APIPA100015')
    RANG_EMAIL = os.getenv('RANG_EMAIL', 'indrajeet@mudrape.com')
    
    # VIYONAPAY Configuration (Grosmart)
    VIYONAPAY_BASE_URL = os.getenv('VIYONAPAY_BASE_URL', 'https://core.viyonapay.com')
    VIYONAPAY_CLIENT_ID = os.getenv('VIYONAPAY_CLIENT_ID', '')
    VIYONAPAY_CLIENT_SECRET = os.getenv('VIYONAPAY_CLIENT_SECRET', '')
    VIYONAPAY_API_KEY = os.getenv('VIYONAPAY_API_KEY', '')
    VIYONAPAY_VPA = os.getenv('VIYONAPAY_VPA', 'vfipl.188690284791@kvb')
    VIYONAPAY_CLIENT_PRIVATE_KEY_PATH = os.getenv('VIYONAPAY_CLIENT_PRIVATE_KEY_PATH', 'keys/viyonapay_client_private.pem')
    VIYONAPAY_SERVER_PUBLIC_KEY_PATH = os.getenv('VIYONAPAY_SERVER_PUBLIC_KEY_PATH', 'keys/viyonapay_server_public.pem')
    VIYONAPAY_WEBHOOK_SECRET_KEY = os.getenv('VIYONAPAY_WEBHOOK_SECRET_KEY', '')  # 16-byte hex key for webhook decryption
    
    # VIYONAPAY_JAHARVIR Configuration
    VIYONAPAY_JAHARVIR_CLIENT_ID = os.getenv('VIYONAPAY_JAHARVIR_CLIENT_ID', '')
    VIYONAPAY_JAHARVIR_CLIENT_SECRET = os.getenv('VIYONAPAY_JAHARVIR_CLIENT_SECRET', '')
    VIYONAPAY_JAHARVIR_API_KEY = os.getenv('VIYONAPAY_JAHARVIR_API_KEY', '')
    VIYONAPAY_JAHARVIR_VPA = os.getenv('VIYONAPAY_JAHARVIR_VPA', '')
    VIYONAPAY_JAHARVIR_CLIENT_PRIVATE_KEY_PATH = os.getenv('VIYONAPAY_JAHARVIR_CLIENT_PRIVATE_KEY_PATH', 'keys/viyonapay_jaharvir_client_private.pem')
    VIYONAPAY_JAHARVIR_SERVER_PUBLIC_KEY_PATH = os.getenv('VIYONAPAY_JAHARVIR_SERVER_PUBLIC_KEY_PATH', 'keys/viyonapay_jaharvir_server_public.pem')
    VIYONAPAY_JAHARVIR_WEBHOOK_SECRET_KEY = os.getenv('VIYONAPAY_JAHARVIR_WEBHOOK_SECRET_KEY', '')  # 16-byte hex key for webhook decryption
    
    # SMTP Email Configuration
    SMTP_HOST = os.getenv('SMTP_HOST', 'smtp.gmail.com')
    SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
    SMTP_USERNAME = os.getenv('SMTP_USERNAME', '')
    SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')
    SMTP_FROM_EMAIL = os.getenv('SMTP_FROM_EMAIL', 'noreply@moneyone.co.in')
    SMTP_FROM_NAME = os.getenv('SMTP_FROM_NAME', 'MoneyOne')
    SMTP_USE_TLS = os.getenv('SMTP_USE_TLS', 'True') == 'True'
    
    # CORS Configuration
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', 'http://localhost:5173,http://localhost:5174').split(',')
    CORS_ALLOW_CREDENTIALS = os.getenv('CORS_ALLOW_CREDENTIALS', 'True') == 'True'
    
    # Uploads Configuration
    UPLOADS_BASE_URL = os.getenv('UPLOADS_BASE_URL', 'http://localhost:5000/uploads')
    UPLOADS_FOLDER = os.getenv('UPLOADS_FOLDER', 'uploads')
    MAX_UPLOAD_SIZE = int(os.getenv('MAX_UPLOAD_SIZE', '5242880'))  # 5MB default
    ALLOWED_EXTENSIONS = os.getenv('ALLOWED_EXTENSIONS', 'jpg,jpeg,png,pdf').split(',')
