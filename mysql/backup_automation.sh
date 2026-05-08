#!/bin/bash

# MySQL Backup Automation Script
# Creates automated backups with timestamp and retention policy

set -e

# Configuration
BACKUP_DIR="./backups/mysql"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
DB_NAME="ride_sharing"
DB_USER="root"
DB_PASS="root123"
RETENTION_DAYS=7

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "========================================="
echo "MySQL Backup Automation"
echo "Started at: $(date)"
echo "========================================="

# Create backup directory if not exists
mkdir -p $BACKUP_DIR

# Backup filename
BACKUP_FILE="$BACKUP_DIR/${DB_NAME}_backup_${TIMESTAMP}.sql.gz"

# Perform backup
echo -e "${YELLOW}Starting database backup...${NC}"

if mysqldump -u $DB_USER -p$DB_PASS $DB_NAME | gzip > $BACKUP_FILE; then
    BACKUP_SIZE=$(du -h $BACKUP_FILE | cut -f1)
    echo -e "${GREEN}✓ Backup successful: $BACKUP_FILE${NC}"
    echo -e "${GREEN}✓ Backup size: $BACKUP_SIZE${NC}"
else
    echo -e "${RED}✗ Backup failed!${NC}"
    exit 1
fi

# Verify backup integrity
echo -e "${YELLOW}Verifying backup integrity...${NC}"
if gzip -t $BACKUP_FILE; then
    echo -e "${GREEN}✓ Backup file is valid${NC}"
else
    echo -e "${RED}✗ Backup file is corrupted!${NC}"
    exit 1
fi

# List recent backups
echo -e "\n${YELLOW}Recent backups:${NC}"
ls -lh $BACKUP_DIR/*.sql.gz | tail -n 5

# Cleanup old backups (retention policy)
echo -e "\n${YELLOW}Cleaning backups older than $RETENTION_DAYS days...${NC}"
find $BACKUP_DIR -name "*.sql.gz" -type f -mtime +$RETENTION_DAYS -delete
DELETED_COUNT=$(find $BACKUP_DIR -name "*.sql.gz" -type f -mtime +$RETENTION_DAYS -print | wc -l)
echo -e "${GREEN}✓ Removed $DELETED_COUNT old backup(s)${NC}"

# Summary
echo -e "\n========================================="
echo -e "${GREEN}Backup completed successfully!${NC}"
echo -e "Backup file: $BACKUP_FILE"
echo -e "Completed at: $(date)"
echo -e "========================================="

# Optional: Upload to cloud (S3, etc.) - Add your cloud upload logic here
# aws s3 cp $BACKUP_FILE s3://your-bucket/backups/
EOF