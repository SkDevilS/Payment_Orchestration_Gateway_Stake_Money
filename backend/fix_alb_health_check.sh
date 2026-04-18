#!/bin/bash
# Fix ALB Health Check 404 Error

echo "=========================================="
echo "ALB Health Check Fix"
echo "=========================================="
echo ""

# Option 1: Update Target Group to check port 5000 directly
echo "OPTION 1: Update Target Group Health Check"
echo "----------------------------------------"
echo "In AWS Console:"
echo "1. Go to EC2 → Target Groups → moneyone-api-tg"
echo "2. Click 'Health checks' tab → Edit"
echo "3. Change settings to:"
echo "   - Protocol: HTTP"
echo "   - Port: 5000 (override)"
echo "   - Path: /health"
echo "   - Success codes: 200"
echo "4. Save changes"
echo ""

# Option 2: Fix nginx to accept all hostnames on port 80
echo "OPTION 2: Fix Nginx Configuration"
echo "----------------------------------------"
echo "Update nginx to accept health checks from ALB"
echo ""

# Backup current config
echo "Creating backup..."
sudo cp /etc/nginx/sites-available/api.moneystake.in /etc/nginx/sites-available/api.moneystake.in.backup.$(date +%Y%m%d_%H%M%S)

# Create new config that accepts all hostnames
cat << 'EOF' | sudo tee /etc/nginx/sites-available/api.moneystake.in
server {
    listen 443 ssl;
    server_name api.moneystake.in;
    
    # SSL certificates
    ssl_certificate /etc/letsencrypt/live/api.moneystake.in/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.moneystake.in/privkey.pem;
    include /etc/letsencrypt/options-ssl-nginx.conf;
    ssl_dhparam /etc/letsencrypt/ssl-dhparams.pem;
    
    # Proxy to gunicorn
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
    
    client_max_body_size 10M;
}

# HTTP server - accepts ALL hostnames for health checks
server {
    listen 80;
    server_name _;  # Accept any hostname
    
    # Health check endpoint (no redirect, direct proxy)
    location /health {
        proxy_pass http://127.0.0.1:5000/health;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        access_log off;  # Don't log health checks
    }
    
    # Redirect all other traffic to HTTPS
    location / {
        if ($host = api.moneystake.in) {
            return 301 https://$host$request_uri;
        }
        return 404;
    }
}
EOF

echo "✅ Nginx config updated"
echo ""

# Test nginx config
echo "Testing nginx configuration..."
sudo nginx -t

if [ $? -eq 0 ]; then
    echo "✅ Nginx config is valid"
    echo ""
    
    # Reload nginx
    echo "Reloading nginx..."
    sudo systemctl reload nginx
    
    if [ $? -eq 0 ]; then
        echo "✅ Nginx reloaded successfully"
        echo ""
    else
        echo "❌ Failed to reload nginx"
        exit 1
    fi
else
    echo "❌ Nginx config has errors"
    echo "Restoring backup..."
    sudo cp /etc/nginx/sites-available/api.moneystake.in.backup.* /etc/nginx/sites-available/api.moneystake.in
    exit 1
fi

# Test health endpoint
echo "Testing health endpoint..."
echo ""

echo "Test 1: Direct to gunicorn (port 5000)"
curl -s http://localhost:5000/health | python3 -m json.tool
echo ""

echo "Test 2: Through nginx (port 80)"
curl -s http://localhost:80/health | python3 -m json.tool
echo ""

echo "Test 3: With ALB-like hostname"
curl -s -H "Host: moneyone-api-tg-1296458412.ap-south-1.elb.amazonaws.com" http://localhost:80/health | python3 -m json.tool
echo ""

echo "=========================================="
echo "Next Steps:"
echo "=========================================="
echo "1. Wait 30-60 seconds for health checks to pass"
echo "2. Check target health in AWS Console"
echo "3. If still failing, use OPTION 1 (change target group to port 5000)"
echo ""
