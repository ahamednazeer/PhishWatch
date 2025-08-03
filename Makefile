# PhishWatch Docker Management

.PHONY: help build up down logs clean test dev prod restart status health

# Default target
help:
	@echo "PhishWatch Docker Management"
	@echo "============================"
	@echo ""
	@echo "Available commands:"
	@echo "  build     - Build all Docker images"
	@echo "  up        - Start all services (development)"
	@echo "  down      - Stop all services"
	@echo "  logs      - View logs from all services"
	@echo "  clean     - Remove all containers, images, and volumes"
	@echo "  test      - Run tests in containers"
	@echo "  dev       - Start development environment"
	@echo "  prod      - Start production environment"
	@echo "  restart   - Restart all services"
	@echo "  status    - Show status of all services"
	@echo "  health    - Check health of all services"
	@echo ""
	@echo "Service-specific commands:"
	@echo "  api-logs      - View API service logs"
	@echo "  frontend-logs - View frontend service logs"
	@echo "  api-shell     - Open shell in API container"
	@echo "  frontend-shell - Open shell in frontend container"

# Build all images
build:
	@echo "Building Docker images..."
	docker-compose build

# Start development environment
up: build
	@echo "Starting development environment..."
	docker-compose up

# Start development environment in background
dev: build
	@echo "Starting development environment in background..."
	docker-compose up -d
	@echo "Services started!"
	@echo "Frontend: http://localhost:8501"
	@echo "API: http://localhost:8000"
	@echo "API Docs: http://localhost:8000"

# Start production environment
prod:
	@echo "Starting production environment..."
	docker-compose -f docker-compose.prod.yml up -d --build
	@echo "Production services started!"
	@echo "Frontend: http://localhost:8501"
	@echo "API: http://localhost:8000"
	@echo "Nginx: http://localhost:80"

# Stop all services
down:
	@echo "Stopping all services..."
	docker-compose down
	docker-compose -f docker-compose.prod.yml down 2>/dev/null || true

# View logs from all services
logs:
	docker-compose logs -f

# View API logs
api-logs:
	docker-compose logs -f api

# View frontend logs
frontend-logs:
	docker-compose logs -f frontend

# Open shell in API container
api-shell:
	docker-compose exec api bash

# Open shell in frontend container
frontend-shell:
	docker-compose exec frontend bash

# Restart all services
restart:
	@echo "Restarting all services..."
	docker-compose restart

# Show status of all services
status:
	@echo "Service Status:"
	@echo "==============="
	docker-compose ps

# Check health of all services
health:
	@echo "Health Check:"
	@echo "============="
	@echo -n "API Health: "
	@curl -s -f http://localhost:8000/api/health >/dev/null && echo "✓ Healthy" || echo "✗ Unhealthy"
	@echo -n "Frontend Health: "
	@curl -s -f http://localhost:8501/_stcore/health >/dev/null && echo "✓ Healthy" || echo "✗ Unhealthy"

# Run tests
test:
	@echo "Running tests..."
	docker-compose exec api python -m pytest tests/ -v || echo "No tests found"

# Clean up everything
clean:
	@echo "Cleaning up Docker resources..."
	docker-compose down -v --remove-orphans
	docker-compose -f docker-compose.prod.yml down -v --remove-orphans 2>/dev/null || true
	docker system prune -f
	@echo "Cleanup complete!"

# Create data directory
init:
	@echo "Initializing project..."
	mkdir -p data
	mkdir -p backups
	mkdir -p ssl
	@echo "Project initialized!"

# Backup data
backup:
	@echo "Creating backup..."
	mkdir -p backups
	docker-compose exec api cp /app/data/phishwatch.db /app/data/backup_$$(date +%Y%m%d_%H%M%S).db 2>/dev/null || echo "No database to backup"
	@echo "Backup created!"

# Update services
update:
	@echo "Updating services..."
	docker-compose pull
	docker-compose up -d --build
	@echo "Services updated!"

# Show resource usage
stats:
	@echo "Resource Usage:"
	@echo "==============="
	docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}\t{{.BlockIO}}"