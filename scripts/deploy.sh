#!/bin/bash
# Deployment script for Financial Market Research Agent

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}Financial Market Research Agent${NC}"
echo -e "${BLUE}Docker Deployment Script${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo -e "${RED}Error: Docker is not installed${NC}"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo -e "${RED}Error: Docker Compose is not installed${NC}"
    exit 1
fi

# Set Docker Compose command
if docker compose version &> /dev/null; then
    DOCKER_COMPOSE="docker compose"
else
    DOCKER_COMPOSE="docker-compose"
fi

# Parse command line arguments
ENVIRONMENT=${1:-dev}
ACTION=${2:-up}

echo -e "${YELLOW}Environment: ${ENVIRONMENT}${NC}"
echo -e "${YELLOW}Action: ${ACTION}${NC}"
echo ""

# Validate environment
if [[ ! "$ENVIRONMENT" =~ ^(dev|prod)$ ]]; then
    echo -e "${RED}Error: Environment must be 'dev' or 'prod'${NC}"
    echo "Usage: $0 [dev|prod] [up|down|restart|logs|build]"
    exit 1
fi

# Set compose file based on environment
if [ "$ENVIRONMENT" = "dev" ]; then
    COMPOSE_FILE="docker-compose.dev.yml"
    ENV_FILE=".env"
else
    COMPOSE_FILE="docker-compose.prod.yml"
    ENV_FILE=".env.production"
fi

# Check if environment file exists
if [ ! -f "$ENV_FILE" ]; then
    echo -e "${RED}Error: $ENV_FILE not found${NC}"
    if [ "$ENVIRONMENT" = "prod" ]; then
        echo -e "${YELLOW}Please create .env.production from .env.production.example${NC}"
    fi
    exit 1
fi

# Function to check if services are healthy
check_health() {
    echo -e "${YELLOW}Checking service health...${NC}"
    sleep 5
    
    # Check API health
    MAX_RETRIES=30
    RETRY_COUNT=0
    
    while [ $RETRY_COUNT -lt $MAX_RETRIES ]; do
        if curl -f -s http://localhost:8000/health > /dev/null 2>&1; then
            echo -e "${GREEN}✓ API is healthy${NC}"
            return 0
        fi
        echo -n "."
        sleep 2
        RETRY_COUNT=$((RETRY_COUNT + 1))
    done
    
    echo -e "${RED}✗ API health check failed${NC}"
    return 1
}

# Execute action
case "$ACTION" in
    up)
        echo -e "${GREEN}Starting services...${NC}"
        $DOCKER_COMPOSE -f $COMPOSE_FILE --env-file $ENV_FILE up -d
        check_health
        echo ""
        echo -e "${GREEN}Services started successfully!${NC}"
        echo -e "${BLUE}API Documentation: http://localhost:8000/docs${NC}"
        if [ "$ENVIRONMENT" = "dev" ]; then
            echo -e "${BLUE}Redis Commander: http://localhost:8081${NC}"
        fi
        ;;
    down)
        echo -e "${YELLOW}Stopping services...${NC}"
        $DOCKER_COMPOSE -f $COMPOSE_FILE down
        echo -e "${GREEN}Services stopped${NC}"
        ;;
    restart)
        echo -e "${YELLOW}Restarting services...${NC}"
        $DOCKER_COMPOSE -f $COMPOSE_FILE restart
        check_health
        echo -e "${GREEN}Services restarted${NC}"
        ;;
    logs)
        $DOCKER_COMPOSE -f $COMPOSE_FILE logs -f
        ;;
    build)
        echo -e "${GREEN}Building images...${NC}"
        $DOCKER_COMPOSE -f $COMPOSE_FILE build --no-cache
        echo -e "${GREEN}Build completed${NC}"
        ;;
    ps)
        $DOCKER_COMPOSE -f $COMPOSE_FILE ps
        ;;
    clean)
        echo -e "${YELLOW}Cleaning up...${NC}"
        $DOCKER_COMPOSE -f $COMPOSE_FILE down -v
        echo -e "${GREEN}Cleanup completed${NC}"
        ;;
    *)
        echo -e "${RED}Unknown action: $ACTION${NC}"
        echo "Available actions: up, down, restart, logs, build, ps, clean"
        exit 1
        ;;
esac

echo ""
echo -e "${BLUE}========================================${NC}"
