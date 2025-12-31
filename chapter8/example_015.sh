# From: chapter8
# Language: bash

#!/bin/bash
# Create intermediate CA

ROOT_CA_DIR="/secure/root-ca"
INTERMEDIATE_CA_DIR="/etc/intermediate-ca"

mkdir -p $INTERMEDIATE_CA_DIR/{certs,private,csr}
cd $INTERMEDIATE_CA_DIR

# Generate intermediate CA key
openssl genrsa -aes256 -out private/intermediate-ca.key 4096
chmod 400 private/intermediate-ca.key

# Generate intermediate CA CSR
openssl req -new -sha256 \
    -key private/intermediate-ca.key \
    -out csr/intermediate-ca.csr \
    -subj "/C=US/ST=State/L=City/O=Bridge/OU=Security/CN=Bridge Intermediate CA"

# Sign with root CA (do this on air-gapped root CA machine)
# Transfer CSR to root CA machine, sign it, transfer back

# On root CA machine:
cd $ROOT_CA_DIR
openssl ca -config root-ca.conf \
    -extensions v3_intermediate_ca \
    -days 3650 -notext -md sha256 \
    -in /path/to/intermediate-ca.csr \
    -out /path/to/intermediate-ca.crt

# Create certificate chain
cat intermediate-ca.crt root-ca.crt > chain.crt

# Create intermediate CA config
cat > intermediate-ca.conf << 'EOF'
[ ca ]
default_ca = CA_default

[ CA_default ]
dir               = /etc/intermediate-ca
certs             = $dir/certs
new_certs_dir     = $dir/certs
database          = $dir/index.txt
serial            = $dir/serial
RANDFILE          = $dir/private/.rand

private_key       = $dir/private/intermediate-ca.key
certificate       = $dir/certs/intermediate-ca.crt

default_days      = 365
default_md        = sha256
preserve          = no
policy            = policy_loose

[ policy_loose ]
countryName             = optional
stateOrProvinceName     = optional
localityName            = optional
organizationName        = optional
organizationalUnitName  = optional
commonName              = supplied
emailAddress            = optional
EOF

# Initialize database
touch index.txt
echo 1000 > serial
