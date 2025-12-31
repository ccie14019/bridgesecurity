# From: chapter5
# Language: bash

#!/bin/bash
# Sign DNS zone with DNSSEC

DOMAIN="bridge.example.com"
ZONEFILE="/etc/bind/zones/db.${DOMAIN}"
KEYDIR="/etc/bind/keys"

cd $KEYDIR

# Sign the zone
dnssec-signzone -A -3 $(head -c 1000 /dev/random | sha1sum | cut -b 1-16) \
    -N INCREMENT -o $DOMAIN -t $ZONEFILE

# This creates a signed zone file: db.bridge.example.com.signed

# Update BIND configuration to use signed zone
cat >> /etc/bind/named.conf.local << EOF
zone "${DOMAIN}" {
    type master;
    file "/etc/bind/zones/db.${DOMAIN}.signed";
    allow-transfer { 10.0.0.0/8; };
    also-notify { 10.0.1.2; 10.0.2.2; };
};
EOF

# Reload BIND
rndc reload

echo "Zone signed and loaded"
