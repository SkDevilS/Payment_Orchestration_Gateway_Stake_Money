#!/bin/bash

# Airpay Payin Deployment Script
# This script helps deploy Airpay payin integration to production

set -e

echo "=========================================="
echo "Airpay Payin Deployment Script"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ $1${NC}"
}

# Check if running as root or with sudo
if [ "$EUID" -ne 0 ]; then 
    print_error "Please run with sudo"
    exit 1
fi

echo "Step 1: Checking Environment Variables"
echo "----------------------------------------"

# Check if .env file exists
if [ ! -f ".env" ]; then
    print_error ".env file not found!"
    exit 1
fi

# Check for Airpay configuration
if grep -q "AIRPAY_BASE_URL" .env && \
   grep -q "AIRPAY_CLIENT_ID" .env && \
   grep -q "AIRPAY_CLIENT_SECRET" .env && \
   grep -q "AIRPAY_MERCHANT_ID" .env && \
   grep -q "AIRPAY_USERNAME" .env && \
   grep -q "AIRPAY_PASSWORD" .env; then
    print_success "Airpay configuration found in .env"
else
    print_error "Airpay configuration missing in .env"
    print_info "Please add the following to your .env file:"
    echo ""
    echo "AIRPAY_BASE_URL=https://kraken.airpay.co.in"
    echo "AIRPAY_CLIENT_ID=<YOUR_CLIENT_ID>"
    echo "AIRPAY_CLIENT_SECRET=<YOUR_CLIENT_SECRET>"
    echo "AIRPAY_MERCHANT_ID=<YOUR_MERCHANT_ID>"
    echo "AIRPAY_USERNAME=<YOUR_USERNAME>"
    echo "AIRPAY_PASSWORD=<YOUR_PASSWORD>"
    echo "AIRPAY_ENCRYPTION_KEY=<AUTO_GENERATED>"
    echo "AIRPAY_SECRET=<YOUR_SECRET>"
    echo ""
    exit 1
fi

echo ""
echo "Step 2: Checking Required Files"
echo "----------------------------------------"

# Check if required files exist
required_files=(
    "airpay_service.py"
    "airpay_routes.py"
    "airpay_callback_routes.py"
    "service_routing_routes.py"
    "payin_routes.py"
    "app.py"
    "config.py"
)

for file in "${required_files[@]}"; do
    if [ -f "$file" ]; then
        print_success "$file exists"
    else
        print_error "$file not found!"
        exit 1
    fi
done

echo ""
echo "Step 3: Checking Database Connection"
echo "----------------------------------------"

# Test database connection
python3 << 'EOF'
import sys
try:
    from database import get_db_connection
    conn = get_db_connection()
    if conn:
        print("✓ Database connection successful")
        conn.close()
        sys.exit(0)
    else:
        print("✗ Database connection failed")
        sys.exit(1)
except Exception as e:
    print(f"✗ Database error: {e}")
    sys.exit(1)
EOF

if [ $? -eq 0 ]; then
    print_success "Database connection verified"
else
    print_error "Database connection failed"
    exit 1
fi

echo ""
echo "Step 4: Checking Required Tables"
echo "----------------------------------------"

# Check if required tables exist
python3 << 'EOF'
import sys
from database import get_db_connection

required_tables = [
    'payin_transactions',
    'merchant_wallet_transactions',
    'service_routing',
    'callback_logs',
    'merchants'
]

try:
    conn = get_db_connection()
    cursor = conn.cursor()
    
    missing_tables = []
    for table in required_tables:
        cursor.execute(f"SHOW TABLES LIKE '{table}'")
        if not cursor.fetchone():
            missing_tables.append(table)
    
    conn.close()
    
    if missing_tables:
        print(f"✗ Missing tables: {', '.join(missing_tables)}")
        sys.exit(1)
    else:
        print("✓ All required tables exist")
        sys.exit(0)
        
except Exception as e:
    print(f"✗ Error checking tables: {e}")
    sys.exit(1)
EOF

if [ $? -eq 0 ]; then
    print_success "All required tables exist"
else
    print_error "Some tables are missing"
    exit 1
fi

echo ""
echo "Step 5: Testing Airpay Service"
echo "----------------------------------------"

# Test Airpay service initialization
python3 << 'EOF'
import sys
try:
    from airpay_service import airpay_service
    print("✓ Airpay service initialized successfully")
    print(f"  Merchant ID: {airpay_service.merchant_id}")
    print(f"  Base URL: {airpay_service.base_url}")
    sys.exit(0)
except Exception as e:
    print(f"✗ Airpay service initialization failed: {e}")
    sys.exit(1)
EOF

if [ $? -eq 0 ]; then
    print_success "Airpay service test passed"
else
    print_error "Airpay service test failed"
    exit 1
fi

echo ""
echo "Step 6: Checking Service Routing"
echo "----------------------------------------"

# Check if Airpay is in service routing
python3 << 'EOF'
import sys
from database import get_db_connection

try:
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT COUNT(*) as count FROM service_routing 
        WHERE pg_partner = 'Airpay' AND service_type = 'PAYIN'
    """)
    
    result = cursor.fetchone()
    count = result['count'] if result else 0
    
    conn.close()
    
    if count > 0:
        print(f"✓ Airpay routing configured ({count} route(s) found)")
        sys.exit(0)
    else:
        print("⚠ No Airpay routing configured")
        print("  You can configure it via admin dashboard or run:")
        print("  INSERT INTO service_routing (merchant_id, service_type, routing_type, pg_partner, priority, is_active)")
        print("  VALUES (NULL, 'PAYIN', 'ALL_USERS', 'Airpay', 1, TRUE);")
        sys.exit(2)
        
except Exception as e:
    print(f"✗ Error checking service routing: {e}")
    sys.exit(1)
EOF

routing_status=$?
if [ $routing_status -eq 0 ]; then
    print_success "Airpay routing configured"
elif [ $routing_status -eq 2 ]; then
    print_warning "Airpay routing not configured (optional)"
else
    print_error "Error checking service routing"
    exit 1
fi

echo ""
echo "Step 7: Creating Log Directory"
echo "----------------------------------------"

# Create logs directory if it doesn't exist
LOG_DIR="/var/www/moneyone/moneyone/backend/logs"
if [ ! -d "$LOG_DIR" ]; then
    mkdir -p "$LOG_DIR"
    chmod 755 "$LOG_DIR"
    print_success "Log directory created: $LOG_DIR"
else
    print_success "Log directory exists: $LOG_DIR"
fi

echo ""
echo "Step 8: Restarting Backend Service"
echo "----------------------------------------"

# Detect service manager and restart
if systemctl list-units --type=service | grep -q "moneyone-backend"; then
    print_info "Restarting moneyone-backend service..."
    systemctl restart moneyone-backend
    sleep 2
    if systemctl is-active --quiet moneyone-backend; then
        print_success "Backend service restarted successfully"
    else
        print_error "Backend service failed to start"
        systemctl status moneyone-backend
        exit 1
    fi
elif command -v supervisorctl &> /dev/null; then
    print_info "Restarting via supervisorctl..."
    supervisorctl restart moneyone-backend
    sleep 2
    if supervisorctl status moneyone-backend | grep -q "RUNNING"; then
        print_success "Backend service restarted successfully"
    else
        print_error "Backend service failed to start"
        supervisorctl status moneyone-backend
        exit 1
    fi
else
    print_warning "Could not detect service manager"
    print_info "Please restart your backend service manually"
fi

echo ""
echo "=========================================="
echo "Deployment Summary"
echo "=========================================="
echo ""
print_success "Airpay Payin Integration Deployed Successfully!"
echo ""
echo "Next Steps:"
echo "1. Configure service routing via admin dashboard"
echo "2. Whitelist callback URL with Airpay:"
echo "   https://api.moneystake.in/api/callback/airpay/payin"
echo "3. Test with a small transaction"
echo "4. Monitor logs at: $LOG_DIR"
echo ""
echo "API Endpoints:"
echo "- Create Order: POST /api/payin/order/create"
echo "- Check Status: GET /api/payin/status/<txn_id>"
echo "- Callback: POST /api/callback/airpay/payin"
echo ""
echo "Documentation: backend/AIRPAY_PAYIN_INTEGRATION_COMPLETE.md"
echo ""
print_success "Deployment Complete!"
echo ""
