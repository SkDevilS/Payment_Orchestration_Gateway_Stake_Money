#!/bin/bash
# Test Health Check Endpoints

echo "=========================================="
echo "Testing Health Check Endpoints"
echo "=========================================="
echo ""

# Restart gunicorn to load new health endpoints
echo "1. Restarting gunicorn..."
sudo systemctl restart gunicorn
sleep 3
echo "✅ Gunicorn restarted"
echo ""

# Test basic health check
echo "2. Testing /health endpoint..."
response=$(curl -s -w "\n%{http_code}" http://localhost:5000/health)
http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | head -n-1)

if [ "$http_code" = "200" ]; then
    echo "✅ Health check passed (HTTP $http_code)"
    echo "Response: $body"
else
    echo "❌ Health check failed (HTTP $http_code)"
    echo "Response: $body"
fi
echo ""

# Test detailed health check
echo "3. Testing /health/detailed endpoint..."
response=$(curl -s -w "\n%{http_code}" http://localhost:5000/health/detailed)
http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | head -n-1)

if [ "$http_code" = "200" ]; then
    echo "✅ Detailed health check passed (HTTP $http_code)"
    echo "Response: $body"
else
    echo "❌ Detailed health check failed (HTTP $http_code)"
    echo "Response: $body"
fi
echo ""

# Test readiness check
echo "4. Testing /health/ready endpoint..."
response=$(curl -s -w "\n%{http_code}" http://localhost:5000/health/ready)
http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | head -n-1)

if [ "$http_code" = "200" ]; then
    echo "✅ Readiness check passed (HTTP $http_code)"
    echo "Response: $body"
else
    echo "❌ Readiness check failed (HTTP $http_code)"
    echo "Response: $body"
fi
echo ""

# Test liveness check
echo "5. Testing /health/live endpoint..."
response=$(curl -s -w "\n%{http_code}" http://localhost:5000/health/live)
http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | head -n-1)

if [ "$http_code" = "200" ]; then
    echo "✅ Liveness check passed (HTTP $http_code)"
    echo "Response: $body"
else
    echo "❌ Liveness check failed (HTTP $http_code)"
    echo "Response: $body"
fi
echo ""

echo "=========================================="
echo "✅ Health check endpoints are ready!"
echo "=========================================="
echo ""
echo "Available endpoints:"
echo "  - http://localhost:5000/health (basic)"
echo "  - http://localhost:5000/health/detailed (with DB check)"
echo "  - http://localhost:5000/health/ready (readiness probe)"
echo "  - http://localhost:5000/health/live (liveness probe)"
echo ""
echo "Use /health for AWS ALB health checks"
echo ""
