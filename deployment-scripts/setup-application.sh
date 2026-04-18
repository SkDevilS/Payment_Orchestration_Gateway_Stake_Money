#!/bin/bash

# MoneyStake Application Setup Script
# Run this after installing dependencies

set -e

APP_DIR="/var/www/moneystake"
BACKEND_DIR="$APP_DIR/backend"
ADMIN_DIR="$APP_DIR/moneystake_admin"
CLIENT_DIR="$APP_DIR/moneystake_client"

echo "=== Setting up MoneyStake Application ==="

# Navigate to application directory
cd $APP_DIR

# Install Python requirements
echo "Installing Python requirements..."
cd $BACKEND_DIR
pip3 install -r requirements.txt

# Build frontend applications
echo "Building Admin Dashboard..."
cd $ADMIN_DIR
npm install
npm run build

echo "Building Client Dashboard..."
cd $CLIENT_DIR
npm install
npm run build

# Create production environment file
echo "Creating production environment file..."
cd $BACKEND_DIR
cat > .env << 'EOF'
# Production Environment Configuration
DB_HOST=moneystake-db.xxxxxxxxx.us-east-1.rds.amazonaws.com
DB_USER=admin
DB_PASSWORD=MoneyStake@2024#DB
DB_NAME=moneystake_production

# JWT Configuration
JWT_SECRET_KEY=moneystake-super-secure-jwt-key-2024-production
JWT_ACCESS_TOKEN_EXPIRES=3600

# CORS Configuration
CORS_ORIGINS=https://yourdomain.com,https://admin.yourdomain.com
CORS_ALLOW_CREDENTIALS=True

# Upload Configuration
UPLOADS_BASE_URL=https://yourdomain.com/uploads
UPLOADS_FOLDER=/var/www/moneystake/uploads
MAX_UPLOAD_SIZE=10485760
ALLOWED_EXTENSIONS=jpg,jpeg,png,pdf

# Email Configuration (Update with your SMTP settings)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=noreply@yourdomain.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=noreply@yourdomain.com
SMTP_FROM_NAME=MoneyStake
SMTP_USE_TLS=True

# Payment Gateway Configurations (Add your actual credentials)
PAYU_MERCHANT_KEY=your-payu-key
PAYU_MERCHANT_SALT=your-payu-salt
PAYU_BASE_URL=https://secure.payu.in
PAYU_TEST_MODE=False

# PayU Payout Configuration
PAYU_PAYOUT_CLIENT_ID=your-payu-payout-client-id
PAYU_PAYOUT_USERNAME=your-payu-payout-username
PAYU_PAYOUT_PASSWORD=your-payu-payout-password
PAYU_PAYOUT_MERCHANT_ID=your-payu-payout-merchant-id
PAYU_PAYOUT_BASE_URL=https://oneapi.payu.in
PAYU_PAYOUT_AUTH_URL=https://accounts.payu.in

# Add other payment gateway configurations as needed
EOF

echo "⚠️  IMPORTANT: Update the .env file with your actual credentials!"

# Create uploads directory
mkdir -p /var/www/moneystake/uploads
chmod 755 /var/www/moneystake/uploads

# Initialize database
echo "Initializing database..."
python3 -c "
from database_pooled import init_database
if init_database():
    print('✅ Database initialized successfully')
else:
    print('❌ Database initialization failed')
    exit(1)
"

# Create admin user
echo "Creating admin user..."
python3 -c "
from database_pooled import get_db_connection
import bcrypt

try:
    conn = get_db_connection()
    if not conn:
        print('❌ Database connection failed')
        exit(1)
        
    with conn.cursor() as cursor:
        password_hash = bcrypt.hashpw('Admin@123'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        cursor.execute('''
            INSERT INTO admin_users (admin_id, password_hash, is_active) 
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE 
            password_hash = VALUES(password_hash),
            is_active = VALUES(is_active)
        ''', ('admin@moneystake.in', password_hash, True))
    conn.commit()
    conn.close()
    print('✅ Admin user created successfully')
    print('   Username: admin@moneystake.in')
    print('   Password: Admin@123')
except Exception as e:
    print(f'❌ Failed to create admin user: {e}')
    exit(1)
"

echo "=== Application setup completed ==="
echo ""
echo "Next steps:"
echo "1. Update .env file with your actual credentials"
echo "2. Set up systemd services: sudo ./setup-services.sh"
echo "3. Configure Nginx: sudo ./setup-nginx.sh"
echo "4. Start services: sudo systemctl start moneystake nginx"