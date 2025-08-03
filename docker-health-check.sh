#!/bin/bash

# PhishWatch Docker Health Check Script
# This script checks if all Docker services are running correctly

set -e

echo "PhishWatch Docker Health Check"
echo "=============================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to check if a service is running
check_service() {
    local service_name=$1
    local url=$2
    local expected_status=${3:-200}
    
    echo -n "Checking $service_name... "
    
    if curl -s -f "$url" > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Healthy${NC}"
        return 0
    else
        echo -e "${RED}✗ Unhealthy${NC}"
        return 1
    fi
}

# Function to check if container is running
check_container() {
    local container_name=$1
    
    echo -n "Checking container $container_name... "
    
    if docker ps --format "table {{.Names}}" | grep -q "$container_name"; then
        echo -e "${GREEN}✓ Running${NC}"
        return 0
    else
        echo -e "${RED}✗ Not running${NC}"
        return 1
    fi
}

# Check if Docker is running
echo -n "Checking Docker daemon... "
if docker info > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Running${NC}"
else
    echo -e "${RED}✗ Not running${NC}"
    echo "Please start Docker and try again."
    exit 1
fi

echo ""

# Check containers
echo "Container Status:"
echo "=================="
check_container "phishwatch-api" || check_container "phishwatch-api-dev" || check_container "phishwatch-api-prod"
check_container "phishwatch-frontend" || check_container "phishwatch-frontend-dev" || check_container "phishwatch-frontend-prod"

echo ""

# Check services
echo "Service Health:"
echo "==============="
check_service "API Health Endpoint" "http://localhost:8000/api/health"
check_service "Frontend Health" "http://localhost:8501/_stcore/health"

echo ""

# Check API functionality
echo "API Functionality:"
echo "=================="
echo -n "Testing API endpoint... "

# Test the main API endpoint
api_response=$(curl -s -X POST "http://localhost:8000/api/check" \
    -H "Content-Type: application/json" \
    -d '{"url": "https://www.google.com"}' \
    -w "%{http_code}" -o /tmp/api_test_response.json)

if [ "$api_response" = "200" ]; then
    echo -e "${GREEN}✓ Working${NC}"
    
    # Check if response contains expected fields
    if jq -e '.url and .isPhishing and .reasons' /tmp/api_test_response.json > /dev/null 2>&1; then
        echo -e "  ${GREEN}✓ Response format correct${NC}"
    else
        echo -e "  ${YELLOW}⚠ Response format unexpected${NC}"
    fi
else
    echo -e "${RED}✗ Failed (HTTP $api_response)${NC}"
fi

# Clean up
rm -f /tmp/api_test_response.json

echo ""

# Show resource usage
echo "Resource Usage:"
echo "==============="
docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}" | head -n 10

echo ""

# Show logs summary
echo "Recent Logs (last 5 lines per service):"
echo "========================================"

for container in $(docker ps --format "{{.Names}}" | grep phishwatch); do
    echo -e "${YELLOW}$container:${NC}"
    docker logs --tail=5 "$container" 2>&1 | sed 's/^/  /'
    echo ""
done

echo "Health check complete!"
echo ""
echo "If all checks passed, your PhishWatch Docker setup is working correctly."
echo "Access the application at:"
echo "  - Frontend: http://localhost:8501"
echo "  - API: http://localhost:8000"
echo "  - API Documentation: http://localhost:8000"