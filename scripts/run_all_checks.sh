#!/bin/bash

# Main orchestration script
# Runs all health checks and backups

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}"
cat << "BANNER"
╔═══════════════════════════════════════════╗
║   DB Health Monitoring Toolkit v1.0       ║
║   Running all health checks...            ║
╚═══════════════════════════════════════════╝
BANNER
echo -e "${NC}"

# Check if Docker containers are running
echo -e "${YELLOW}Checking Docker containers...${NC}"
if ! docker ps | grep -q mysql_health_db; then
    echo "Starting Docker containers..."
    cd "$PROJECT_DIR"
    docker-compose up -d
    sleep 10
fi

# Run MySQL Health Check
echo -e "\n${GREEN}1. Running MySQL Health Check...${NC}"
cd "$PROJECT_DIR"
python3 mysql/health_check.py

# Run MySQL Backup
echo -e "\n${GREEN}2. Running MySQL Backup...${NC}"
bash mysql/backup_automation.sh

# Run EXPLAIN Analyzer
echo -e "\n${GREEN}3. Running SQL EXPLAIN Analyzer...${NC}"
python3 mysql/explain_analyzer.py

# Run Redis Monitor
echo -e "\n${GREEN}4. Running Redis Monitor...${NC}"
python3 redis/monitor.py

echo -e "\n${BLUE}✓ All health checks completed!${NC}"
echo "Check ./backups/mysql/ for backup files"