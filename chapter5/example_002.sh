# From: chapter5
# Language: bash

#!/bin/bash
# Generate DNSSEC keys for bridge.example.com

DOMAIN="bridge.example.com"
KEYDIR="/etc/bind/keys"

mkdir -p $KEYDIR
cd $KEYDIR

# Generate Zone Signing Key (ZSK)
# This key signs individual records
dnssec-keygen -a ECDSAP256SHA256 -n ZONE $DOMAIN

# Generate Key Signing Key (KSK)
# This key signs the DNSKEY records
dnssec-keygen -a ECDSAP256SHA256 -n ZONE -f KSK $DOMAIN

# Set appropriate permissions
chmod 600 K${DOMAIN}*.private
chmod 644 K${DOMAIN}*.key

echo "Keys generated:"
ls -l K${DOMAIN}*
