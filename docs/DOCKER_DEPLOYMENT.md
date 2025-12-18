# Financial Market Research Agent - Docker Deployment Guide

## 📋 Table of Contents

1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Quick Start](#quick-start)
4. [Configuration Files](#configuration-files)
5. [Deployment Options](#deployment-options)
6. [Environment Variables](#environment-variables)
7. [Services](#services)
8. [Networking](#networking)
9. [Volumes and Data Persistence](#volumes-and-data-persistence)
10. [Health Checks](#health-checks)
11. [Security](#security)
12. [Monitoring](#monitoring)
13. [Troubleshooting](#troubleshooting)

---

## 🎯 Overview

This guide covers Docker deployment for the Financial Market Research Agent, including:

- **Multi-stage builds** for optimized production images
- **Development** and **production** configurations
- **Service orchestration** with Docker Compose
- **Redis** for caching and rate limiting
- **PostgreSQL** for persistent storage
- **Nginx** reverse proxy for production
- **Health checks** and **restart policies**

---

## 📦 Prerequisites

### Required

- **Docker**: 20.10 or higher
- **Docker Compose**: 2.0 or higher (or Docker Compose V1: 1.29+)
- **API Keys**: Google Gemini API, News API

### Optional

- **SSL Certificates** (for HTTPS in production)
- **Domain Name** (for production deployment)

### Installation

```bash
# Install Docker (Ubuntu/Debian)
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose (if not included with Docker)
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Verify installation
docker --version
docker-compose --version
```

---

## 🚀 Quick Start

### Development Mode

```bash
# 1. Clone the repository
git clone <repository-url>
cd "Financial Market Research Agent"

# 2. Copy environment file
cp .env.example .env

# 3. Update .env with your API keys
nano .env  # or use your preferred editor

# 4. Start development environment
chmod +x scripts/deploy.sh
./scripts/deploy.sh dev up

# 5. Access the application
# API: http://localhost:8000
# Docs: http://localhost:8000/docs
# Redis UI: http://localhost:8081
```

### Production Mode

```bash
# 1. Create production environment file
cp .env.production.example .env.production

# 2. Update with production values
nano .env.production

# 3. Start production environment
./scripts/deploy.sh prod up

# 4. Access via domain or IP
# https://yourdomain.com
```

---

## 📁 Configuration Files

### Docker Files

| File | Purpose | Use Case |
|------|---------|----------|
| `Dockerfile` | Production build | Multi-stage, optimized, non-root user |
| `Dockerfile.dev` | Development build | Hot-reload, debugging tools |
| `.dockerignore` | Build context exclusions | Faster builds, smaller images |

### Compose Files

| File | Purpose | Services |
|------|---------|----------|
| `docker-compose.yml` | Basic setup | API + Redis |
| `docker-compose.dev.yml` | Development | API + Redis + Redis Commander |
| `docker-compose.prod.yml` | Production | API + Redis + PostgreSQL + Nginx |

### Supporting Files

| File | Purpose |
|------|---------|
| `.env.example` | Development environment template |
| `.env.production.example` | Production environment template |
| `scripts/deploy.sh` | Deployment automation script |
| `scripts/healthcheck.sh` | Health check script |
| `scripts/init-db.sql` | Database initialization |
| `nginx/nginx.conf` | Nginx reverse proxy config |

---

## 🎛️ Deployment Options

### Option 1: Basic Deployment (API + Redis)

```bash
# Use default docker-compose.yml
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f api
```

### Option 2: Development Deployment

```bash
# Hot-reload enabled, debugging tools included
docker-compose -f docker-compose.dev.yml up -d

# Benefits:
# - Source code mounted as volume (changes reflect immediately)
# - Redis Commander UI for debugging
# - Extended logging
```

### Option 3: Production Deployment

```bash
# Full production stack with all services
docker-compose -f docker-compose.prod.yml up -d

# Includes:
# - Load-balanced API instances
# - PostgreSQL database
# - Nginx reverse proxy
# - SSL/TLS support
```

### Option 4: Using Deployment Script

```bash
# Make script executable
chmod +x scripts/deploy.sh

# Development
./scripts/deploy.sh dev up      # Start
./scripts/deploy.sh dev down    # Stop
./scripts/deploy.sh dev restart # Restart
./scripts/deploy.sh dev logs    # View logs
./scripts/deploy.sh dev build   # Rebuild

# Production
./scripts/deploy.sh prod up
./scripts/deploy.sh prod down
./scripts/deploy.sh prod restart
./scripts/deploy.sh prod logs
```

---

## 🔧 Environment Variables

### Required Variables

```bash
# API Keys (Required)
GOOGLE_API_KEY=your-google-gemini-api-key
NEWS_API_KEY=your-news-api-key

# API Configuration
API_SECRET_KEY=generate-a-secure-random-key
```

### Optional Variables

```bash
# Alpha Vantage (optional)
ALPHA_VANTAGE_API_KEY=your-key

# Server Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4

# CORS
ALLOWED_ORIGINS=http://localhost:3000,https://yourdomain.com

# Rate Limiting
RATE_LIMIT_FREE=10
RATE_LIMIT_BASIC=100
RATE_LIMIT_PREMIUM=1000

# Redis (if using external Redis)
REDIS_URL=redis://localhost:6379
REDIS_PASSWORD=your-password

# Database (if using PostgreSQL)
DATABASE_URL=postgresql://user:pass@host:5432/db
POSTGRES_PASSWORD=secure-password

# Logging
LOG_LEVEL=info
```

### Generating Secure Keys

```bash
# Generate API_SECRET_KEY
python3 -c "import secrets; print(secrets.token_urlsafe(32))"

# Generate REDIS_PASSWORD
openssl rand -base64 32

# Generate POSTGRES_PASSWORD
openssl rand -base64 32
```

---

## 🔌 Services

### API Service

**Image**: Custom build from `Dockerfile`  
**Port**: 8000  
**Health Check**: `GET /health`  
**Volumes**:
- `./reports:/app/reports`
- `./logs:/app/logs`
- `./data:/app/data`

**Resource Limits** (Production):
- CPU: 2 cores max, 1 core reserved
- Memory: 4GB max, 2GB reserved

### Redis Service

**Image**: `redis:7-alpine`  
**Port**: 6379  
**Purpose**: Caching, rate limiting  
**Health Check**: `redis-cli ping`  
**Volume**: `redis-data:/data`

**Configuration**:
```bash
# Persistence enabled
--appendonly yes

# Memory limit
--maxmemory 512mb
--maxmemory-policy allkeys-lru

# Password (production)
--requirepass your-password
```

### PostgreSQL Service (Optional)

**Image**: `postgres:15-alpine`  
**Port**: 5432  
**Purpose**: Persistent storage  
**Health Check**: `pg_isready`  
**Volume**: `postgres-data:/var/lib/postgresql/data`

**Tables**:
- `users` - User accounts and API keys
- `rate_limits` - Rate limiting data
- `queries` - Query logging
- `reports` - Generated reports

### Nginx Service (Production)

**Image**: `nginx:alpine`  
**Ports**: 80 (HTTP), 443 (HTTPS)  
**Purpose**: Reverse proxy, load balancing, SSL termination  
**Configuration**: `nginx/nginx.conf`

**Features**:
- HTTPS redirect
- Rate limiting
- Security headers
- Load balancing
- Gzip compression

---

## 🌐 Networking

### Development Network

```yaml
networks:
  financial-agent-dev-network:
    driver: bridge
```

**Services can communicate using container names:**
- API: `http://api:8000`
- Redis: `redis://redis:6379`

### Production Network

```yaml
networks:
  financial-agent-prod-network:
    driver: bridge
    ipam:
      config:
        - subnet: 172.21.0.0/16
```

**Internal communication only, Nginx handles external traffic.**

---

## 💾 Volumes and Data Persistence

### Named Volumes

```yaml
volumes:
  redis-data:         # Redis persistence
  postgres-data:      # PostgreSQL data
  prometheus-data:    # Monitoring data (optional)
  grafana-data:       # Dashboard data (optional)
```

### Bind Mounts

```yaml
volumes:
  - ./reports:/app/reports              # Generated reports
  - ./logs:/app/logs                    # Application logs
  - ./data:/app/data                    # ChromaDB, cache
  - ./reports_output:/app/reports_output # Report outputs
```

### Volume Management

```bash
# List volumes
docker volume ls

# Inspect volume
docker volume inspect financial-agent_redis-data

# Backup volume
docker run --rm -v financial-agent_redis-data:/data -v $(pwd):/backup alpine tar czf /backup/redis-backup.tar.gz -C /data .

# Restore volume
docker run --rm -v financial-agent_redis-data:/data -v $(pwd):/backup alpine tar xzf /backup/redis-backup.tar.gz -C /data

# Remove volume
docker volume rm financial-agent_redis-data
```

---

## 🏥 Health Checks

### API Health Check

```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 40s
```

**Health Endpoint Response**:
```json
{
  "status": "healthy",
  "timestamp": "2025-12-19T10:30:00Z",
  "version": "1.0.0",
  "dependencies": {
    "redis": "connected",
    "database": "connected"
  }
}
```

### Redis Health Check

```yaml
healthcheck:
  test: ["CMD", "redis-cli", "ping"]
  interval: 10s
  timeout: 5s
  retries: 5
```

### PostgreSQL Health Check

```yaml
healthcheck:
  test: ["CMD-SHELL", "pg_isready -U financial_agent"]
  interval: 10s
  timeout: 5s
  retries: 5
```

### Manual Health Check

```bash
# Run health check script
chmod +x scripts/healthcheck.sh
./scripts/healthcheck.sh

# Check specific service
docker-compose exec api curl -f http://localhost:8000/health
```

---

## 🔒 Security

### Image Security

- ✅ **Multi-stage builds** - Smaller attack surface
- ✅ **Non-root user** - Runs as `appuser`
- ✅ **Minimal base image** - `python:3.10-slim`
- ✅ **No unnecessary packages** - Only runtime dependencies

### Network Security

- ✅ **Isolated networks** - Services in private network
- ✅ **Port exposure control** - Only necessary ports exposed
- ✅ **Nginx reverse proxy** - No direct API access in production

### Application Security

- ✅ **API key authentication** - Required for all endpoints
- ✅ **Rate limiting** - Prevents abuse
- ✅ **HTTPS/TLS** - Encrypted communication
- ✅ **Security headers** - XSS, CSRF, clickjacking protection
- ✅ **Password hashing** - Bcrypt for credentials
- ✅ **Environment isolation** - Secrets in environment variables

### Best Practices

```bash
# 1. Use secrets management (Docker Swarm)
echo "my-secret-password" | docker secret create postgres_password -

# 2. Scan images for vulnerabilities
docker scan financial-agent-api:latest

# 3. Keep images updated
docker-compose pull
docker-compose up -d

# 4. Use read-only root filesystem
read_only: true
tmpfs:
  - /tmp
  - /app/logs

# 5. Limit capabilities
cap_drop:
  - ALL
cap_add:
  - NET_BIND_SERVICE
```

---

## 📊 Monitoring

### Basic Monitoring

```bash
# View logs
docker-compose logs -f api

# View resource usage
docker stats

# Check container health
docker-compose ps
```

### Advanced Monitoring (Optional)

Enable Prometheus and Grafana in `docker-compose.prod.yml`:

```bash
# Uncomment prometheus and grafana services
# Start monitoring stack
docker-compose -f docker-compose.prod.yml up -d prometheus grafana

# Access:
# Prometheus: http://localhost:9090
# Grafana: http://localhost:3000
```

### Logging

```bash
# Application logs
tail -f logs/app.log

# Container logs
docker-compose logs -f --tail=100 api

# Nginx access logs
docker-compose exec nginx tail -f /var/log/nginx/access.log

# Nginx error logs
docker-compose exec nginx tail -f /var/log/nginx/error.log
```

---

## 🐛 Troubleshooting

### Common Issues

#### 1. Port Already in Use

```bash
# Error: bind: address already in use
# Solution: Kill process on port 8000
sudo lsof -i :8000
sudo kill -9 <PID>

# Or use different port
API_PORT=8001 docker-compose up -d
```

#### 2. Permission Denied

```bash
# Error: Permission denied on volumes
# Solution: Fix permissions
sudo chown -R $USER:$USER reports logs data reports_output

# Or run with proper user
docker-compose run --user $(id -u):$(id -g) api
```

#### 3. Container Won't Start

```bash
# Check logs
docker-compose logs api

# Check if environment variables are set
docker-compose config

# Rebuild without cache
docker-compose build --no-cache
```

#### 4. Health Check Failing

```bash
# Check API directly
docker-compose exec api curl http://localhost:8000/health

# Check if API is running
docker-compose exec api ps aux

# Restart service
docker-compose restart api
```

#### 5. Database Connection Failed

```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# Check database logs
docker-compose logs postgres

# Connect to database
docker-compose exec postgres psql -U financial_agent -d financial_agent
```

### Debug Commands

```bash
# Enter container shell
docker-compose exec api bash

# Check environment variables
docker-compose exec api env

# Check Python packages
docker-compose exec api pip list

# Test API manually
docker-compose exec api python -c "from financial_agent.api.app import app; print('OK')"

# Check network connectivity
docker-compose exec api ping redis
docker-compose exec api ping postgres
```

### Cleanup

```bash
# Stop and remove containers
docker-compose down

# Remove volumes (WARNING: deletes data)
docker-compose down -v

# Remove images
docker-compose down --rmi all

# Full cleanup
docker system prune -a --volumes
```

---

## 📚 Additional Resources

### Documentation

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Nginx Documentation](https://nginx.org/en/docs/)

### Project Documentation

- [API Documentation](docs/API.md)
- [API Quick Start](API_QUICKSTART.md)
- [Project Structure](PROJECT_STRUCTURE.md)
- [Setup Guide](SETUP.md)

---

## 🎯 Next Steps

1. **Configure environment variables** in `.env` or `.env.production`
2. **Obtain API keys** (Google Gemini, News API)
3. **Choose deployment mode** (dev or prod)
4. **Start services** using deployment script
5. **Test API** at http://localhost:8000/docs
6. **Configure monitoring** (optional)
7. **Set up CI/CD** for automated deployments
8. **Configure SSL certificates** for production HTTPS

---

## 💡 Tips

- Use `.env.local` for local overrides (add to `.gitignore`)
- Enable demo keys in development: `ENABLE_DEMO_KEYS=true`
- Use Docker Compose profiles for optional services
- Set up log rotation for production deployments
- Use Docker secrets for sensitive data in production
- Enable Prometheus metrics for production monitoring
- Use health checks for automated container restarts
- Implement backup strategies for volumes

---

**Happy Deploying! 🚀**
