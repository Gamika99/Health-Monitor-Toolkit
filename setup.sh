#!/bin/bash

# Project setup script

set -e

echo "Setting up DB Health Toolkit..."

# Create directories
mkdir -p mysql/data redis/data elasticsearch/data backups/mysql screenshots

# Install Python dependencies
echo "Installing Python packages..."
pip3 install -r requirements.txt

# Start Docker containers
echo "Starting Docker containers..."
docker-compose up -d

# Wait for MySQL to be ready
echo "Waiting for MySQL to be ready..."
sleep 15

# Test connections
echo "Testing connections..."
python3 -c "import mysql.connector; mysql.connector.connect(host='localhost', user='root', password='root123', database='ride_sharing')"
echo "✅ MySQL connection successful"

python3 -c "import redis; r=redis.Redis(); r.ping()"
echo "✅ Redis connection successful"

echo "Setup complete! Run 'bash scripts/run_all_checks.sh' to start monitoring"