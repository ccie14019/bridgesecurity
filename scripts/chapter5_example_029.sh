# From: chapter5
# Language: bash

#!/bin/bash
# DNSSEC key rotation script

DOMAIN="bridge.example.com"
ZONEFILE="/etc/bind/zones/db.${DOMAIN}"
KEYDIR="/etc/bind/keys"

cd $KEYDIR

# Check ZSK age
ZSK_FILE=$(ls -t K${DOMAIN}*.key | grep -v "KSK" | head -1)
ZSK_AGE=$(( ($(date +%s) - $(stat -c %Y $ZSK_FILE)) / 86400 ))

if [ $ZSK_AGE -gt 90 ]; then
    echo "ZSK is $ZSK_AGE days old, rotating..."
    
    # Generate new ZSK
    NEW_ZSK=$(dnssec-keygen -a ECDSAP256SHA256 -n ZONE $DOMAIN)
    
    # Add new key to zone
    cat K${NEW_ZSK}.key >> $ZONEFILE
    
    # Re-sign with both old and new keys (double signature period)
    dnssec-signzone -A -3 $(head -c 1000 /dev/random | sha1sum | cut -b 1-16) \
        -N INCREMENT -o $DOMAIN -t $ZONEFILE
    
    rndc reload $DOMAIN
    
    echo "New ZSK published, waiting for propagation..."
    sleep 86400  # Wait 24 hours
    
    # Remove old ZSK from zone
    OLD_ZSK=$(ls -t K${DOMAIN}*.key | grep -v "KSK" | grep -v "$NEW_ZSK" | head -1)
    sed -i "/$OLD_ZSK/d" $ZONEFILE
    
    # Re-sign with new key only
    dnssec-signzone -A -3 $(head -c 1000 /dev/random | sha1sum | cut -b 1-16) \
        -N INCREMENT -o $DOMAIN -t $ZONEFILE
    
    rndc reload $DOMAIN
    
    # Archive old key
    mkdir -p $KEYDIR/archive
    mv K${OLD_ZSK}.* $KEYDIR/archive/
    
    echo "ZSK rotation complete"
fi

# Check KSK age (rotate less frequently)
KSK_FILE=$(ls -t K${DOMAIN}*.key | grep "KSK" | head -1)
KSK_AGE=$(( ($(date +%s) - $(stat -c %Y $KSK_FILE)) / 86400 ))

if [ $KSK_AGE -gt 365 ]; then
    echo "KSK is $KSK_AGE days old, rotation required"
    echo "Manual KSK rotation needed (requires DS record update with registrar)"
    # KSK rotation is more complex and typically done manually
fi
