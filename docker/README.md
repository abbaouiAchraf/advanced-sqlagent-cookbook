# Docker Deployment Guide

This directory contains Docker configuration files for deploying the Advanced SQL Agent in various environments.

## Quick Start

### 1. Prerequisites
- Docker and Docker Compose installed
- Azure OpenAI credentials configured in `.env` file

### 2. Basic Deployment (SQLite)
```bash
# Copy environment template
cp .env.example .env
# Edit .env with your Azure OpenAI credentials

# Build and start services
docker-compose up --build
```

### 3. PostgreSQL Deployment
```bash
# Start with PostgreSQL database
docker-compose --profile postgres up --build
```

## Service Overview

### Default Services (SQLite)
- **sql-agent** (port 8501): Main interactive application
- **streamlit-web** (port 8502): Web interface

### PostgreSQL Profile Services  
- **postgres** (port 5432): PostgreSQL database
- **sql-agent-postgres** (port 8503): SQL Agent with PostgreSQL

## Configuration

### Environment Variables
Configure these in your `.env` file:

```bash
# Azure OpenAI (Required)
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=your-api-key-here
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4
AZURE_OPENAI_API_VERSION=2024-06-01

# Database (Optional - defaults to SQLite)
DATABASE_URL=sqlite:///./data/sql_agent.db

# Logging (Optional)
LOG_LEVEL=INFO
```

### Database Configuration

#### SQLite (Default)
- Data persists in `./data/` directory
- No additional setup required
- Perfect for development and testing

#### PostgreSQL (Production)
- Requires PostgreSQL profile: `docker-compose --profile postgres up`
- Database: `sqlagent`
- User: `sqlagent` / Password: `sqlagent123`
- Data persists in Docker volume

### Custom Database
To use your own database, update the `DATABASE_URL` environment variable:

```bash
# PostgreSQL
DATABASE_URL=postgresql://user:password@host:5432/database

# SQL Server
DATABASE_URL=mssql+pyodbc://user:password@server/database?driver=ODBC+Driver+17+for+SQL+Server

# MySQL
DATABASE_URL=mysql+pymysql://user:password@host:3306/database
```

## Usage Examples

### Development Workflow
```bash
# Start development environment
docker-compose up --build

# Access services:
# - Interactive CLI: docker exec -it advanced-sql-agent python main.py
# - Web interface: http://localhost:8502
```

### Production Deployment
```bash
# Production with PostgreSQL
docker-compose --profile postgres up -d --build

# Check logs
docker-compose logs -f sql-agent-postgres

# Access services:
# - Interactive CLI: docker exec -it advanced-sql-agent-pg python main.py  
# - Web interface: http://localhost:8503
```

### Scaling Web Interface
```bash
# Scale Streamlit instances
docker-compose up --scale streamlit-web=3

# Or use external load balancer
docker-compose up streamlit-web
```

## Troubleshooting

### Common Issues

**1. Azure OpenAI Connection Failed**
- Verify `.env` file has correct credentials
- Check network connectivity to Azure
- Ensure deployment name matches your Azure resource

**2. Database Connection Issues**
- For PostgreSQL: wait for database to be ready (use health checks)
- For custom databases: verify connection string format
- Check firewall rules and network access

**3. Port Conflicts**
```bash
# Change ports in docker-compose.yml
ports:
  - "8080:8501"  # Change 8501 to avoid conflicts
```

**4. Memory Issues**
```bash
# Increase container memory limits
deploy:
  resources:
    limits:
      memory: 2G
```

### Debugging
```bash
# View logs
docker-compose logs sql-agent
docker-compose logs streamlit-web

# Interactive debugging
docker exec -it advanced-sql-agent bash

# Check container health
docker ps
docker stats
```

## Security Considerations

### Production Checklist
- [ ] Use strong database passwords
- [ ] Secure Azure OpenAI API keys
- [ ] Configure proper firewall rules
- [ ] Use HTTPS with reverse proxy
- [ ] Regular security updates
- [ ] Monitor resource usage
- [ ] Backup database regularly

### Network Security
```bash
# Create custom network
docker network create sql-agent-secure

# Update docker-compose.yml to use custom network
networks:
  default:
    external: true
    name: sql-agent-secure
```

## Monitoring

### Health Checks
```bash
# Add to docker-compose.yml services
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:8501/"]
  interval: 30s
  timeout: 10s
  retries: 3
```

### Resource Monitoring
```bash
# Monitor container resources
docker stats advanced-sql-agent

# View system resource usage
docker system df
```

## Backup and Recovery

### SQLite Backup
```bash
# Backup SQLite database
docker cp advanced-sql-agent:/app/data/sql_agent.db ./backup/
```

### PostgreSQL Backup
```bash
# Backup PostgreSQL
docker exec sql-agent-postgres pg_dump -U sqlagent sqlagent > backup.sql

# Restore PostgreSQL
docker exec -i sql-agent-postgres psql -U sqlagent sqlagent < backup.sql
```