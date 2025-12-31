# From: chapter8
# Language: bash

#!/bin/bash
# Install and configure Certbot

# Install Certbot
apt-get update
apt-get install -y certbot python3-certbot-nginx

# Obtain certificate for API gateway
certbot --nginx \
    -d api.bridge.example.com \
    -d www.bridge.example.com \
    --email admin@bridge.example.com \
    --agree-tos \
    --no-eff-email \
    --redirect

# Certbot automatically:
# 1. Validates domain ownership via HTTP-01 challenge
# 2. Obtains certificate from Let's Encrypt
# 3. Configures Nginx with certificate
# 4. Sets up automatic renewal

# Test automatic renewal
certbot renew --dry-run

# Set up automatic renewal (already configured by default)
# Certbot installs systemd timer that runs twice daily
systemctl status certbot.timer
