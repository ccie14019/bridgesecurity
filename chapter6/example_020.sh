# From: chapter6
# Language: bash

#!/bin/bash
# Generate validator certificates

# Create CA
openssl genrsa -out ca.key 4096
openssl req -new -x509 -days 3650 -key ca.key -out ca.crt \
    -subj "/C=US/ST=State/L=City/O=Bridge/CN=Bridge CA"

# Generate validator certificate
for i in {1..10}; do
    # Generate private key
    openssl genrsa -out validator${i}.key 2048
    
    # Generate CSR
    openssl req -new -key validator${i}.key -out validator${i}.csr \
        -subj "/C=US/ST=State/L=City/O=Bridge/CN=validator${i}.bridge.example.com"
    
    # Sign certificate
    openssl x509 -req -in validator${i}.csr -CA ca.crt -CAkey ca.key \
        -CAcreateserial -out validator${i}.crt -days 365
    
    echo "Generated certificate for validator${i}"
done
