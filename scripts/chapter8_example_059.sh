# From: chapter8
# Language: bash

#!/bin/bash
# Create private CA for validator mTLS

CA_DIR="/etc/bridge-ca"
mkdir -p $CA_DIR/{certs,private,csr}
cd $CA_DIR

# Generate CA private key
openssl genrsa -aes256 -out private/ca.key 4096
chmod 400 private/ca.key

# Generate CA certificate
openssl req -new -x509 -days 3650 -key private/ca.key -out certs/ca.crt \
    -subj "/C=US/ST=State/L=City/O=Bridge/OU=Security/CN=Bridge CA"

# Create CA configuration
cat > ca.conf << 'EOF'
[ ca ]
default_ca = CA_default

[ CA_default ]
dir               = /etc/bridge-ca
certs             = $dir/certs
new_certs_dir     = $dir/certs
database          = $dir/index.txt
serial            = $dir/serial
RANDFILE          = $dir/private/.rand

private_key       = $dir/private/ca.key
certificate       = $dir/certs/ca.crt

default_days      = 365
default_md        = sha256
preserve          = no
policy            = policy_strict

[ policy_strict ]
countryName             = match
stateOrProvinceName     = match
organizationName        = match
organizationalUnitName  = optional
commonName              = supplied
emailAddress            = optional

[ req ]
default_bits        = 2048
distinguished_name  = req_distinguished_name
string_mask         = utf8only
default_md          = sha256

[ req_distinguished_name ]
countryName                     = Country Name (2 letter code)
stateOrProvinceName             = State or Province Name
localityName                    = Locality Name
0.organizationName              = Organization Name
organizationalUnitName          = Organizational Unit Name
commonName                      = Common Name
emailAddress                    = Email Address

[ v3_validator ]
subjectKeyIdentifier = hash
authorityKeyIdentifier = keyid,issuer
basicConstraints = CA:FALSE
keyUsage = critical, digitalSignature, keyEncipherment
extendedKeyUsage = serverAuth, clientAuth
EOF

# Initialize CA database
touch index.txt
echo 1000 > serial

echo "CA created successfully"
