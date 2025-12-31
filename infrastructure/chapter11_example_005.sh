# From: chapter11
# Language: bash

#!/bin/bash
# Production deployment script with safety checks

set -euo pipefail

ENVIRONMENT="production"
DEPLOYMENT_ID=$(date +%Y%m%d_%H%M%S)
LOG_FILE="/var/log/deployments/${DEPLOYMENT_ID}.log"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1" | tee -a "$LOG_FILE"
}

error() {
    echo -e "${RED}[$(date +'%Y-%m-%d %H:%M:%S')] ERROR:${NC} $1" | tee -a "$LOG_FILE"
}

warn() {
    echo -e "${YELLOW}[$(date +'%Y-%m-%d %H:%M:%S')] WARNING:${NC} $1" | tee -a "$LOG_FILE"
}

# Pre-deployment checks
pre_deployment_checks() {
    log "Running pre-deployment checks..."
    
    # Check if maintenance window
    current_hour=$(date +%H)
    if [ "$current_hour" -lt 2 ] || [ "$current_hour" -gt 6 ]; then
        warn "Deploying outside maintenance window (02:00-06:00 UTC)"
        read -p "Continue? (yes/no): " confirm
        if [ "$confirm" != "yes" ]; then
            error "Deployment cancelled"
            exit 1
        fi
    fi
    
    # Check system health
    log "Checking system health..."
    if ! python3 scripts/health-check.py --environment "$ENVIRONMENT"; then
        error "System health check failed"
        exit 1
    fi
    
    # Check backup status
    log "Verifying recent backups..."
    if ! python3 scripts/verify-backups.py --max-age 24; then
        error "No recent backups found"
        exit 1
    fi
    
    # Check monitoring
    log "Verifying monitoring systems..."
    if ! curl -sf http://prometheus:9090/-/healthy > /dev/null; then
        error "Prometheus not healthy"
        exit 1
    fi
    
    log "Pre-deployment checks passed"
}

# Create deployment snapshot
create_snapshot() {
    log "Creating pre-deployment snapshot..."
    
    # Snapshot current state
    python3 scripts/snapshot-state.py \
        --environment "$ENVIRONMENT" \
        --output "/backups/snapshots/${DEPLOYMENT_ID}.json"
    
    # Backup databases
    for i in {1..3}; do
        log "Backing up database $i..."
        pg_dump -h "db-${i}.${ENVIRONMENT}.bridge.internal" \
                -U bridge \
                -d bridge_db \
                -F c \
                -f "/backups/db/db-${i}_${DEPLOYMENT_ID}.dump"
    done
    
    log "Snapshot created"
}

# Deploy infrastructure
deploy_infrastructure() {
    log "Deploying infrastructure changes..."
    
    cd terraform/
    
    # Initialize Terraform
    terraform init -upgrade
    
    # Plan changes
    terraform plan -out=tfplan
    
    # Show plan
    terraform show tfplan
    
    # Confirm
    read -p "Apply these changes? (yes/no): " confirm
    if [ "$confirm" != "yes" ]; then
        error "Deployment cancelled"
        exit 1
    fi
    
    # Apply changes
    terraform apply tfplan
    
    cd ..
    
    log "Infrastructure deployed"
}

# Deploy validators
deploy_validators() {
    log "Deploying validator updates..."
    
    # Deploy to canary first
    log "Deploying to canary validator..."
    ansible-playbook \
        -i inventory/production \
        -l canary \
        playbooks/deploy-validators.yml \
        --extra-vars "deployment_id=${DEPLOYMENT_ID}"
    
    # Wait and monitor
    log "Monitoring canary for 10 minutes..."
    sleep 600
    
    # Check canary health
    if ! python3 scripts/check-validator-health.py --validator canary; then
        error "Canary deployment failed"
        rollback
        exit 1
    fi
    
    # Deploy to remaining validators (rolling)
    log "Deploying to remaining validators..."
    ansible-playbook \
        -i inventory/production \
        -l validators:!canary \
        playbooks/deploy-validators.yml \
        --extra-vars "deployment_id=${DEPLOYMENT_ID}" \
        --serial 2  # Deploy 2 at a time
    
    log "Validators deployed"
}

# Run smoke tests
run_smoke_tests() {
    log "Running smoke tests..."
    
    if ! python3 scripts/smoke-tests.py --environment "$ENVIRONMENT"; then
        error "Smoke tests failed"
        rollback
        exit 1
    fi
    
    log "Smoke tests passed"
}

# Verify deployment
verify_deployment() {
    log "Verifying deployment..."
    
    # Check all validators are healthy
    for i in {1..10}; do
        if ! python3 scripts/check-validator-health.py --validator "$i"; then
            error "Validator $i unhealthy"
            rollback
            exit 1
        fi
    done
    
    # Check consensus
    if ! python3 scripts/check-consensus.py; then
        error "Consensus check failed"
        rollback
        exit 1
    fi
    
    # Check transaction processing
    if ! python3 scripts/test-transaction.py; then
        error "Transaction test failed"
        rollback
        exit 1
    fi
    
    log "Deployment verified"
}

# Rollback
rollback() {
    error "Rolling back deployment..."
    
    # Restore from snapshot
    python3 scripts/restore-snapshot.py \
        --snapshot "/backups/snapshots/${DEPLOYMENT_ID}.json"
    
    # Restore databases
    for i in {1..3}; do
        log "Restoring database $i..."
        pg_restore -h "db-${i}.${ENVIRONMENT}.bridge.internal" \
                   -U bridge \
                   -d bridge_db \
                   -c \
                   "/backups/db/db-${i}_${DEPLOYMENT_ID}.dump"
    done
    
    # Rollback Terraform
    cd terraform/
    terraform apply -auto-approve -refresh=false \
        -var="rollback=true"
    cd ..
    
    error "Rollback complete"
}

# Post-deployment tasks
post_deployment() {
    log "Running post-deployment tasks..."
    
    # Update documentation
    python3 scripts/update-deployment-docs.py \
        --deployment-id "$DEPLOYMENT_ID"
    
    # Send notifications
    python3 scripts/send-notification.py \
        --type "deployment_success" \
        --deployment-id "$DEPLOYMENT_ID"
    
    # Clean up old backups
    find /backups/snapshots -mtime +30 -delete
    find /backups/db -mtime +30 -delete
    
    log "Post-deployment tasks complete"
}

# Main deployment flow
main() {
    log "Starting deployment ${DEPLOYMENT_ID}"
    
    # Run checks
    pre_deployment_checks
    
    # Create snapshot
    create_snapshot
    
    # Deploy
    deploy_infrastructure
    deploy_validators
    
    # Test
    run_smoke_tests
    verify_deployment
    
    # Finalize
    post_deployment
    
    log "Deployment ${DEPLOYMENT_ID} completed successfully"
}

# Run deployment
main
