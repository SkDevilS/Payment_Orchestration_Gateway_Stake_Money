#!/bin/bash

echo "🧹 Clearing Python Cache and Verifying Code..."
echo "=============================================="

cd /var/www/moneystake/moneystake/backend

# Clear Python cache
echo "Clearing __pycache__ directories..."
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find . -type f -name "*.pyc" -delete 2>/dev/null || true

echo "✅ Cache cleared"

# Verify the api_ledger_routes.py file
echo ""
echo "Checking api_ledger_routes.py for f-string usage..."
if grep -n 'f"""' api_ledger_routes.py; then
    echo "❌ Found f-string usage - this is the problem!"
else
    echo "✅ No f-string usage found"
fi

echo ""
echo "Checking for .format() usage..."
if grep -n '\.format(' api_ledger_routes.py | head -5; then
    echo "✅ Found .format() usage (this is correct)"
else
    echo "⚠️  No .format() usage found"
fi

echo ""
echo "Done. Now restart the backend."