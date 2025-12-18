#!/bin/bash
# Health check script for Docker containers

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "🏥 Financial Market Research Agent - Health Check"
echo "=================================================="

# Check API health
echo -n "Checking API health... "
if curl -f -s http://localhost:8000/health > /dev/null 2>&1; then
    echo -e "${GREEN}✓ API is healthy${NC}"
else
    echo -e "${RED}✗ API is not responding${NC}"
    exit 1
fi

# Check Redis (if Redis URL is set)
if [ ! -z "$REDIS_URL" ]; then
    echo -n "Checking Redis connection... "
    if redis-cli -u $REDIS_URL ping > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Redis is connected${NC}"
    else
        echo -e "${YELLOW}⚠ Redis connection failed${NC}"
    fi
fi

# Check database (if Database URL is set)
if [ ! -z "$DATABASE_URL" ]; then
    echo -n "Checking database connection... "
    # This would need psql or python script to verify
    echo -e "${YELLOW}⚠ Database check not implemented${NC}"
fi

# Check disk space
echo -n "Checking disk space... "
DISK_USAGE=$(df -h /app | tail -1 | awk '{print $5}' | sed 's/%//')
if [ $DISK_USAGE -lt 80 ]; then
    echo -e "${GREEN}✓ Disk usage: ${DISK_USAGE}%${NC}"
else
    echo -e "${YELLOW}⚠ Disk usage high: ${DISK_USAGE}%${NC}"
fi

# Check memory
echo -n "Checking memory... "
if command -v free > /dev/null 2>&1; then
    MEM_USAGE=$(free | grep Mem | awk '{print int($3/$2 * 100)}')
    if [ $MEM_USAGE -lt 90 ]; then
        echo -e "${GREEN}✓ Memory usage: ${MEM_USAGE}%${NC}"
    else
        echo -e "${YELLOW}⚠ Memory usage high: ${MEM_USAGE}%${NC}"
    fi
else
    echo -e "${YELLOW}⚠ Memory check not available${NC}"
fi

echo "=================================================="
echo -e "${GREEN}Health check completed successfully!${NC}"
exit 0
