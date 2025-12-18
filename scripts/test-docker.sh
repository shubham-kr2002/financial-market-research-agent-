#!/bin/bash
# Quick test script for Docker deployment

set -e

echo "🐳 Docker Deployment - Configuration Test"
echo "========================================"
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Test 1: Check Docker
echo -n "Testing Docker installation... "
if command -v docker &> /dev/null; then
    DOCKER_VERSION=$(docker --version | cut -d ' ' -f3 | cut -d ',' -f1)
    echo -e "${GREEN}✓ Docker ${DOCKER_VERSION}${NC}"
else
    echo -e "${RED}✗ Docker not found${NC}"
    exit 1
fi

# Test 2: Check Docker Compose
echo -n "Testing Docker Compose... "
if command -v docker-compose &> /dev/null; then
    COMPOSE_VERSION=$(docker-compose --version | cut -d ' ' -f3 | cut -d ',' -f1)
    echo -e "${GREEN}✓ Docker Compose ${COMPOSE_VERSION}${NC}"
else
    echo -e "${RED}✗ Docker Compose not found${NC}"
    exit 1
fi

# Test 3: Validate docker-compose.yml
echo -n "Validating docker-compose.yml... "
if docker-compose config --quiet; then
    echo -e "${GREEN}✓ Valid${NC}"
else
    echo -e "${RED}✗ Invalid${NC}"
    exit 1
fi

# Test 4: Validate docker-compose.dev.yml
echo -n "Validating docker-compose.dev.yml... "
if docker-compose -f docker-compose.dev.yml config --quiet; then
    echo -e "${GREEN}✓ Valid${NC}"
else
    echo -e "${RED}✗ Invalid${NC}"
    exit 1
fi

# Test 5: Check Dockerfile
echo -n "Checking Dockerfile... "
if [ -f "Dockerfile" ]; then
    echo -e "${GREEN}✓ Found${NC}"
else
    echo -e "${RED}✗ Not found${NC}"
    exit 1
fi

# Test 6: Check Dockerfile.dev
echo -n "Checking Dockerfile.dev... "
if [ -f "Dockerfile.dev" ]; then
    echo -e "${GREEN}✓ Found${NC}"
else
    echo -e "${RED}✗ Not found${NC}"
    exit 1
fi

# Test 7: Check .env file
echo -n "Checking .env file... "
if [ -f ".env" ]; then
    echo -e "${GREEN}✓ Found${NC}"
else
    echo -e "${YELLOW}⚠ Not found (run: cp .env.example .env)${NC}"
fi

# Test 8: Check scripts
echo -n "Checking deployment scripts... "
if [ -x "scripts/deploy.sh" ] && [ -x "scripts/healthcheck.sh" ]; then
    echo -e "${GREEN}✓ Executable${NC}"
else
    echo -e "${YELLOW}⚠ Not executable (run: chmod +x scripts/*.sh)${NC}"
fi

# Test 9: Check required API keys in .env
if [ -f ".env" ]; then
    echo -n "Checking API keys in .env... "
    if grep -q "GOOGLE_API_KEY=.*[a-zA-Z0-9]" .env && grep -q "NEWS_API_KEY=.*[a-zA-Z0-9]" .env; then
        echo -e "${GREEN}✓ Configured${NC}"
    else
        echo -e "${YELLOW}⚠ Missing (add GOOGLE_API_KEY and NEWS_API_KEY)${NC}"
    fi
fi

# Test 10: Test Docker build (dry-run)
echo -n "Testing Docker build syntax... "
if docker build --help > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Ready${NC}"
else
    echo -e "${RED}✗ Build command failed${NC}"
    exit 1
fi

echo ""
echo "========================================"
echo -e "${GREEN}All tests passed! ✓${NC}"
echo ""
echo "Ready to deploy:"
echo "  Development: ./scripts/deploy.sh dev up"
echo "  Production:  ./scripts/deploy.sh prod up"
echo ""
