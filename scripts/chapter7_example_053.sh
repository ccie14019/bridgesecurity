# From: chapter7
# Language: bash

#!/bin/bash
# Automated backup and restore system

BACKUP_DIR="/backups"
S3_BUCKET="s3://bridge-backups"
REGIONS=("us-east" "eu-west" "apac-southeast")

backup_region() {
    local region=$1
    local timestamp=$(date +%Y%m%d_%H%M%S)
    local backup_name="${region}_${timestamp}"
    
    echo "Backing up $region..."
    
    # Backup database
    pg_dump -h ${region}-db.bridge.example.com \
            -U bridge \
            -d bridge_db \
            -F c \
            -f ${BACKUP_DIR}/${backup_name}_db.dump
    
    # Backup validator state
    for i in {1..3}; do
        rsync -avz \
            validator${i}.${region}.bridge.example.com:/data/validator/ \
            ${BACKUP_DIR}/${backup_name}_validator${i}/
    done
    
    # Backup configuration
    tar czf ${BACKUP_DIR}/${backup_name}_config.tar.gz \
        /etc/bridge/ \
        /etc/wireguard/ \
        /etc/nginx/
    
    # Upload to S3
    aws s3 sync ${BACKUP_DIR}/ ${S3_BUCKET}/${region}/
    
    # Keep only last 30 days locally
    find ${BACKUP_DIR} -name "${region}_*" -mtime +30 -delete
    
    echo "Backup complete: $backup_name"
}

restore_region() {
    local region=$1
    local backup_name=$2
    
    echo "Restoring $region from $backup_name..."
    
    # Download from S3
    aws s3 sync ${S3_BUCKET}/${region}/${backup_name}/ ${BACKUP_DIR}/
    
    # Restore database
    pg_restore -h ${region}-db.bridge.example.com \
               -U bridge \
               -d bridge_db \
               -c \
               ${BACKUP_DIR}/${backup_name}_db.dump
    
    # Restore validator state
    for i in {1..3}; do
        rsync -avz \
            ${BACKUP_DIR}/${backup_name}_validator${i}/ \
            validator${i}.${region}.bridge.example.com:/data/validator/
    done
    
    # Restore configuration
    tar xzf ${BACKUP_DIR}/${backup_name}_config.tar.gz -C /
    
    echo "Restore complete"
}

# Backup all regions
for region in "${REGIONS[@]}"; do
    backup_region $region
done

# Verify backups
for region in "${REGIONS[@]}"; do
    latest=$(ls -t ${BACKUP_DIR}/${region}_* | head -1)
    echo "Latest backup for $region: $latest"
    
    # Test restore in isolated environment
    # (implementation depends on your setup)
done
