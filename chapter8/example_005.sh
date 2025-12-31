# From: chapter8
# Language: bash

#!/bin/bash
# /etc/letsencrypt/renewal-hooks/deploy/reload-services.sh

# This script runs after successful certificate renewal

RENEWED_DOMAINS="$RENEWED_DOMAINS"
RENEWED_LINEAGE="$RENEWED_LINEAGE"

echo "Certificate renewed for: $RENEWED_DOMAINS"

# Reload Nginx
if [[ "$RENEWED_DOMAINS" == *"api.bridge.example.com"* ]]; then
    echo "Reloading Nginx..."
    systemctl reload nginx
fi

# Restart validator services
if [[ "$RENEWED_DOMAINS" == *"validator"* ]]; then
    echo "Restarting validators..."
    systemctl restart validator@1
    systemctl restart validator@2
    systemctl restart validator@3
fi

# Update load balancer certificates
if [[ "$RENEWED_DOMAINS" == *"api.bridge.example.com"* ]]; then
    echo "Updating load balancer..."
    aws elbv2 modify-listener \
        --listener-arn arn:aws:elasticloadbalancing:... \
        --certificates CertificateArn=arn:aws:acm:...
fi

# Send notification
curl -X POST https://hooks.slack.com/services/YOUR/WEBHOOK/URL \
    -H 'Content-Type: application/json' \
    -d "{&quot;text&quot;: &quot;✓ Certificates renewed for $RENEWED_DOMAINS&quot;}"

echo "Certificate renewal complete"
