# From: chapter8
# Language: bash

#!/bin/bash
# Generate certificates for validators

CA_DIR="/etc/bridge-ca"
VALIDATOR_ID=$1

if [ -z "$VALIDATOR_ID" ]; then
    echo "Usage: $0 <validator_id>"
    exit 1
fi

cd $CA_DIR

# Generate validator private key
openssl genrsa -out private/validator${VALIDATOR_ID}.key 2048
chmod 400 private/validator${VALIDATOR_ID}.key

# Generate certificate signing request
openssl req -new \
    -key private/validator${VALIDATOR_ID}.key \
    -out csr/validator${VALIDATOR_ID}.csr \
    -subj "/C=US/ST=State/L=City/O=Bridge/OU=Validators/CN=validator${VALIDATOR_ID}.bridge.example.com"

# Sign certificate with CA
openssl ca -config ca.conf \
    -extensions v3_validator \
    -days 365 -notext -md sha256 \
    -in csr/validator${VALIDATOR_ID}.csr \
    -out certs/validator${VALIDATOR_ID}.crt \
    -batch

echo "Certificate generated for validator${VALIDATOR_ID}"
echo "Certificate: $CA_DIR/certs/validator${VALIDATOR_ID}.crt"
echo "Private Key: $CA_DIR/private/validator${VALIDATOR_ID}.key"
echo "CA Certificate: $CA_DIR/certs/ca.crt"
