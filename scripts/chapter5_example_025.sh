# From: chapter5
# Language: bash

#!/bin/bash
# Automatic DNSSEC re-signing script
# Run daily via cron

DOMAIN="bridge.example.com"
ZONEFILE="/etc/bind/zones/db.${DOMAIN}"
KEYDIR="/etc/bind/keys"

cd $KEYDIR

# Check if signatures are expiring soon (within 7 days)
EXPIRY=$(dnssec-verify -o $DOMAIN $ZONEFILE.signed 2>&1 | grep "expires" | head -1 | awk '{print $4}')
EXPIRY_EPOCH=$(date -d "$EXPIRY" +%s)
NOW_EPOCH=$(date +%s)
DAYS_UNTIL_EXPIRY=$(( ($EXPIRY_EPOCH - $NOW_EPOCH) / 86400 ))

if [ $DAYS_UNTIL_EXPIRY -lt 7 ]; then
    echo "Signatures expiring in $DAYS_UNTIL_EXPIRY days, re-signing..."
    
    # Re-sign zone
    dnssec-signzone -A -3 $(head -c 1000 /dev/random | sha1sum | cut -b 1-16) \
        -N INCREMENT -o $DOMAIN -t $ZONEFILE
    
    # Reload BIND
    rndc reload $DOMAIN
    
    echo "Zone re-signed successfully"
else
    echo "Signatures valid for $DAYS_UNTIL_EXPIRY days, no action needed"
fi
