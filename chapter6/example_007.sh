# From: chapter6
# Language: bash

#!/bin/bash
# Generate WireGuard keys for each validator

for i in {1..10}; do
    mkdir -p /etc/wireguard/validator${i}
    cd /etc/wireguard/validator${i}
    
    # Generate private key
    wg genkey > private.key
    chmod 600 private.key
    
    # Generate public key
    wg pubkey < private.key > public.key
    
    echo "Validator ${i}:"
    echo "  Private: $(cat private.key)"
    echo "  Public: $(cat public.key)"
    echo
done
