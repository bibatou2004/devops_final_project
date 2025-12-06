#!/bin/bash

echo "=========================================="
echo "TESTS API - DEVOPS PROJECT"
echo "=========================================="
echo ""

BASE_URL="http://localhost:8000"

# Couleurs
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Compteurs
PASS=0
FAIL=0

# Fonction de test
test_endpoint() {
    local method=$1
    local endpoint=$2
    local data=$3
    local expected_code=$4
    local description=$5
    
    echo -n "Testing $description... "
    
    if [ -z "$data" ]; then
        response=$(curl -s -w "\n%{http_code}" -X "$method" "$BASE_URL$endpoint")
    else
        response=$(curl -s -w "\n%{http_code}" -X "$method" "$BASE_URL$endpoint" \
            -H 'Content-Type: application/json' \
            -d "$data")
    fi
    
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | sed '$d')
    
    if [[ "$http_code" == "$expected_code"* ]]; then
        echo -e "${GREEN}PASS${NC} (HTTP $http_code)"
        ((PASS++))
    else
        echo -e "${RED}FAIL${NC} (Expected $expected_code, got $http_code)"
        echo "  Response: $body"
        ((FAIL++))
    fi
}

# Tests
echo "1. Health Checks"
test_endpoint "GET" "/health" "" "200" "Health Check"
test_endpoint "GET" "/ready" "" "200" "Readiness Check"
echo ""

echo "2. CRUD Operations"
test_endpoint "POST" "/tasks" '{"title":"Test Task","description":"Test"}' "201" "Create Task"
test_endpoint "GET" "/tasks" "" "200" "List Tasks"
test_endpoint "GET" "/tasks/1" "" "200" "Get Single Task"
test_endpoint "PUT" "/tasks/1" '{"completed":true}' "200" "Update Task"
test_endpoint "DELETE" "/tasks/999" "" "404" "Delete Non-existent Task"
echo ""

echo "3. Statistics"
test_endpoint "GET" "/stats" "" "200" "Get Statistics"
echo ""

echo "=========================================="
echo "RESULTATS"
echo "=========================================="
echo -e "${GREEN}PASSED: $PASS${NC}"
echo -e "${RED}FAILED: $FAIL${NC}"
echo "TOTAL: $((PASS + FAIL))"
echo ""

if [ $FAIL -eq 0 ]; then
    echo -e "${GREEN}TOUS LES TESTS PASSES!${NC}"
    exit 0
else
    echo -e "${RED}CERTAINS TESTS ONT ECHOUE${NC}"
    exit 1
fi

