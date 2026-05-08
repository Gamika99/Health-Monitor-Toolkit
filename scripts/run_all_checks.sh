#!/bin/bash

# Main orchestration script
# Runs all health checks and backups

set -e

# Set Python path for Windows
export PATH="/c/Users/MSI/AppData/Local/Programs/Python/Python312:/c/Users/MSI/AppData/Local/Programs/Python/Python312/Scripts:$PATH"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${BLUE}"
cat << "BANNER"
╔═══════════════════════════════════════════╗
║   DB Health Monitoring Toolkit v1.0       ║
║   Running all health checks...            ║
╚═══════════════════════════════════════════╝
BANNER
echo -e "${NC}"

# Check if Python works
if ! command -v python &> /dev/null; then
    echo -e "${RED}❌ Python not found!${NC}"
    echo "Please run: export PATH=\"/c/Users/MSI/AppData/Local/Programs/Python/Python312:\$PATH\""
    exit 1
fi

echo -e "${GREEN}✅ Python: $(python --version)${NC}"

# Determine docker compose command
if command -v docker-compose &> /dev/null; then
    COMPOSE_CMD="docker-compose"
else
    COMPOSE_CMD="docker compose"
fi

# Check if Docker containers are running
echo -e "${YELLOW}Checking Docker containers...${NC}"
if ! docker ps | grep -q mysql_health_db; then
    echo "Starting Docker containers..."
    cd "$PROJECT_DIR"
    $COMPOSE_CMD up -d
    sleep 10
fi

# Run MySQL Health Check
echo -e "\n${GREEN}1. Running MySQL Health Check...${NC}"
cd "$PROJECT_DIR"
python mysql/health_check.py

# Check if health check succeeded
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ MySQL Health Check completed${NC}"
else
    echo -e "${RED}❌ MySQL Health Check failed${NC}"
fi

# Run MySQL Backup
echo -e "\n${GREEN}2. Running MySQL Backup...${NC}"
bash mysql/backup_automation.sh

# Run EXPLAIN Analyzer
echo -e "\n${GREEN}3. Running SQL EXPLAIN Analyzer...${NC}"
python mysql/explain_analyzer.py

# Run Redis Monitor
echo -e "\n${GREEN}4. Running Redis Monitor...${NC}"
python redis/monitor.py

echo -e "\n${BLUE}✓ All health checks completed!${NC}"
echo "Check ./backups/mysql/ for backup files"