#!/bin/bash

# Project setup script - Windows Python path fix

set -e

echo "Setting up DB Health Toolkit..."

# Find Python automatically
if command -v python &> /dev/null; then
    PYTHON_CMD="python"
elif command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif [ -f "/c/Users/MSI/AppData/Local/Programs/Python/Python312/python.exe" ]; then
    PYTHON_CMD="/c/Users/MSI/AppData/Local/Programs/Python/Python312/python"
elif [ -f "/c/Program Files/Python312/python.exe" ]; then
    PYTHON_CMD="/c/Program Files/Python312/python"
else
    echo "❌ Python not found! Please add Python to PATH"
    echo "Run: export PATH=\"/c/Users/MSI/AppData/Local/Programs/Python/Python312:\$PATH\""
    exit 1
fi

echo "✅ Using Python: $($PYTHON_CMD --version)"

# Create directories
mkdir -p mysql/data redis/data backups/mysql screenshots

# Install Python packages (skip if already installed)
echo "Installing Python packages..."
$PYTHON_CMD -m pip install -q mysql-connector-python redis tabulate colorama python-dotenv

# Check Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker not found"
    exit 1
fi

echo "✅ Docker found: $(docker --version)"

# Check if containers are running
if ! docker ps | grep -q mysql_health_db; then
    echo "Starting Docker containers..."
    docker compose up -d
    sleep 15
else
    echo "✅ Docker containers already running"
fi

# Wait for MySQL
echo "Waiting for MySQL to be ready (10 seconds)..."
sleep 10

# Test connections
echo "Testing connections..."

if docker exec mysql_health_db mysqladmin ping -uroot -proot123 &> /dev/null; then
    echo "✅ MySQL connection successful"
else
    echo "⚠️  MySQL not ready yet"
fi

if docker exec redis_cache redis-cli PING &> /dev/null; then
    echo "✅ Redis connection successful"
fi

echo ""
echo "========================================="
echo "✅ Setup complete!"
echo "========================================="
echo ""
echo "To run health checks, use:"
echo "  $PYTHON_CMD mysql/health_check.py"
echo "  $PYTHON_CMD redis/monitor.py"
echo "  bash mysql/backup_automation.sh"
echo ""

# Run MySQL health check automatically
echo "Running MySQL health check..."
$PYTHON_CMD mysql/health_check.py