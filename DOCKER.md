# PhishWatch Docker Setup

This document provides instructions for running PhishWatch using Docker and Docker Compose.

## Prerequisites

- Docker (version 20.10 or later)
- Docker Compose (version 2.0 or later)

## Quick Start

### Development Environment

1. **Clone the repository and navigate to the project directory:**
   ```bash
   cd /path/to/PhishWatch
   ```

2. **Build and start the services:**
   ```bash
   docker-compose up --build
   ```

3. **Access the applications:**
   - **Streamlit Frontend:** http://localhost:8501
   - **FastAPI Backend:** http://localhost:8000
   - **API Documentation:** http://localhost:8000 (Swagger UI)

### Production Environment

For production deployment with additional features like Nginx reverse proxy:

```bash
docker-compose -f docker-compose.prod.yml up --build -d
```

## Services

### API Service (FastAPI Backend)
- **Port:** 8000
- **Health Check:** http://localhost:8000/api/health
- **Features:**
  - Phishing detection algorithms
  - RESTful API endpoints
  - Automatic health monitoring
  - Data persistence

### Frontend Service (Streamlit)
- **Port:** 8501
- **Features:**
  - Web-based user interface
  - Real-time phishing analysis
  - Interactive results display
  - Responsive design

### Nginx (Production Only)
- **Port:** 80 (HTTP), 443 (HTTPS)
- **Features:**
  - Reverse proxy
  - Load balancing
  - Rate limiting
  - Security headers

## Configuration

### Environment Variables

#### API Service
- `DEBUG`: Enable/disable debug mode (default: true for dev, false for prod)
- `DB_PATH`: Path to the database file (default: /app/data/phishwatch.db)

#### Frontend Service
- `API_URL`: URL of the API service (default: http://api:8000/api/check)

### Data Persistence

The application data is stored in Docker volumes:
- **Development:** `./data` directory (bind mount)
- **Production:** `phishwatch-data` named volume

## Docker Commands

### Basic Operations

```bash
# Build and start services
docker-compose up --build

# Start services in background
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs

# View logs for specific service
docker-compose logs api
docker-compose logs frontend

# Restart a service
docker-compose restart api
```

### Development Commands

```bash
# Rebuild a specific service
docker-compose build api

# Run commands in a container
docker-compose exec api bash
docker-compose exec frontend bash

# View container status
docker-compose ps

# Remove all containers and volumes
docker-compose down -v
```

### Production Commands

```bash
# Start production environment
docker-compose -f docker-compose.prod.yml up -d

# Scale services (if needed)
docker-compose -f docker-compose.prod.yml up -d --scale api=2

# Update services
docker-compose -f docker-compose.prod.yml pull
docker-compose -f docker-compose.prod.yml up -d
```

## Monitoring and Logs

### Health Checks

Both services include health checks:
- **API:** `curl -f http://localhost:8000/api/health`
- **Frontend:** `curl -f http://localhost:8501/_stcore/health`

### Log Management

Logs are configured with rotation:
- **Max size:** 10MB per file
- **Max files:** 3 files per service
- **Format:** JSON

View logs:
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f api

# Last 100 lines
docker-compose logs --tail=100 frontend
```

## Troubleshooting

### Common Issues

1. **Port conflicts:**
   ```bash
   # Check if ports are in use
   lsof -i :8000
   lsof -i :8501
   
   # Modify ports in docker-compose.yml if needed
   ```

2. **Permission issues:**
   ```bash
   # Fix data directory permissions
   sudo chown -R $USER:$USER ./data
   ```

3. **Container won't start:**
   ```bash
   # Check container logs
   docker-compose logs api
   
   # Inspect container
   docker-compose exec api bash
   ```

4. **API connection issues:**
   ```bash
   # Test API connectivity
   curl http://localhost:8000/api/health
   
   # Check network connectivity between containers
   docker-compose exec frontend ping api
   ```

### Performance Tuning

#### Resource Limits (Production)
The production configuration includes resource limits:
- **API:** 1 CPU, 512MB RAM (limit), 0.5 CPU, 256MB RAM (reservation)
- **Frontend:** 0.5 CPU, 256MB RAM (limit), 0.25 CPU, 128MB RAM (reservation)

#### Scaling
```bash
# Scale API service
docker-compose -f docker-compose.prod.yml up -d --scale api=3

# Scale with load balancer
docker-compose -f docker-compose.prod.yml up -d --scale api=2 --scale frontend=2
```

## Security Considerations

### Production Security
- Change default ports if needed
- Use HTTPS with proper SSL certificates
- Configure firewall rules
- Regular security updates
- Monitor logs for suspicious activity

### SSL/TLS Setup
For HTTPS in production:
1. Place SSL certificates in `./ssl/` directory
2. Update nginx.conf with SSL configuration
3. Modify docker-compose.prod.yml to mount SSL certificates

## Backup and Recovery

### Database Backup
```bash
# Create backup
docker-compose exec api cp /app/data/phishwatch.db /app/data/backup_$(date +%Y%m%d_%H%M%S).db

# Copy backup to host
docker cp phishwatch-api:/app/data/backup_*.db ./backups/
```

### Volume Backup
```bash
# Backup named volume
docker run --rm -v phishwatch-data:/data -v $(pwd)/backups:/backup alpine tar czf /backup/phishwatch-data-$(date +%Y%m%d_%H%M%S).tar.gz -C /data .
```

## Development

### Local Development with Docker

1. **Mount source code for live reloading:**
   ```yaml
   # Add to docker-compose.yml under api service
   volumes:
     - ./api:/app
     - ./data:/app/data
   ```

2. **Install development dependencies:**
   ```bash
   docker-compose exec api pip install -r requirements-dev.txt
   ```

3. **Run tests:**
   ```bash
   docker-compose exec api python -m pytest
   ```

## Support

For issues related to Docker setup:
1. Check the logs: `docker-compose logs`
2. Verify Docker and Docker Compose versions
3. Ensure all required ports are available
4. Check system resources (CPU, memory, disk space)

For application-specific issues, refer to the main README.md file.