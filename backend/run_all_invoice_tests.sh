#!/bin/bash
# Master script to run all invoice endpoint tests

echo "================================================================================"
echo "INVOICE ENDPOINT - COMPLETE TEST SUITE"
echo "================================================================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Change to backend directory
cd "$(dirname "$0")"

echo -e "${BLUE}Current directory: $(pwd)${NC}"
echo ""

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    echo -e "${GREEN}Activating virtual environment...${NC}"
    source venv/bin/activate
    echo ""
fi

# Test 1: Check Flask routes
echo -e "${BLUE}═══════════════════════════════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}TEST 1: Checking Flask Routes${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════════════════════════════${NC}"
python3 check_flask_routes.py
ROUTES_EXIT=$?
echo ""

# Test 2: Check backend logs
echo -e "${BLUE}═══════════════════════════════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}TEST 2: Checking Backend Logs${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════════════════════════════${NC}"
bash check_backend_logs.sh
echo ""

# Test 3: Run comprehensive API tests
echo -e "${BLUE}═══════════════════════════════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}TEST 3: Running Comprehensive API Tests${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════════════════════════════${NC}"
python3 test_invoice_comprehensive.py
API_EXIT=$?
echo ""

# Summary
echo -e "${BLUE}═══════════════════════════════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}TEST SUMMARY${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════════════════════════════${NC}"

if [ $ROUTES_EXIT -eq 0 ]; then
    echo -e "${GREEN}✓ Flask Routes Check: PASSED${NC}"
else
    echo -e "${RED}✗ Flask Routes Check: FAILED${NC}"
fi

if [ $API_EXIT -eq 0 ]; then
    echo -e "${GREEN}✓ API Tests: PASSED${NC}"
else
    echo -e "${RED}✗ API Tests: FAILED${NC}"
fi

echo ""
echo -e "${BLUE}═══════════════════════════════════════════════════════════════════════════════${NC}"

# Exit with failure if any test failed
if [ $ROUTES_EXIT -ne 0 ] || [ $API_EXIT -ne 0 ]; then
    echo -e "${RED}Some tests failed. Check the output above for details.${NC}"
    exit 1
else
    echo -e "${GREEN}All tests passed!${NC}"
    exit 0
fi
