# From: chapter8
# Language: bash

#!/bin/bash
# DNS-01 challenge with Cloudflare

# Install Cloudflare plugin
apt-get install -y python3-certbot-dns-cloudflare

# Create Cloudflare credentials file
cat > /root/.secrets/cloudflare.ini << EOF
dns_cloudflare_api_token = YOUR_CLOUDFLARE_API_TOKEN
EOF

chmod 600 /root/.secrets/cloudflare.ini

# Obtain certificate using DNS challenge
certbot certonly \
    --dns-cloudflare \
    --dns-cloudflare-credentials /root/.secrets/cloudflare.ini \
    -d validator1.internal.bridge.example.com \
    -d validator2.internal.bridge.example.com \
    -d validator3.internal.bridge.example.com \
    --email admin@bridge.example.com \
    --agree-tos

# Certificate is saved to:
# /etc/letsencrypt/live/validator1.internal.bridge.example.com/
