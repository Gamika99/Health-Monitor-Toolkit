# Database Health Monitoring Toolkit

A comprehensive database health monitoring and automation toolkit for MySQL and Redis, built with Python and Bash.

## 🚀 Features

- **MySQL Health Checks**: Monitor connections, table sizes, uptime, and slow queries
- **Automated Backups**: Compressed backups with retention policy
- **Query Performance Analysis**: EXPLAIN analyzer with index recommendations
- **Redis Monitoring**: Memory usage, cache hit ratio, and slow log analysis
- **Docker Support**: Local development with production-like environment
- **Elasticsearch Ready**: Bonus integration for log analytics

## 📋 Prerequisites

- Docker & Docker Compose
- Python 3.8+
- MySQL client tools
- Git

## 🛠️ Quick Start

```bash
# Clone repository
git clone https://github.com/Gamika99/Health-Monitor-Toolkit.git

# Run setup
bash setup.sh

# Run all health checks
bash scripts/run_all_checks.sh