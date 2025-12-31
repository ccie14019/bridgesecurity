# From: chapter8
# Language: bash

#!/bin/bash
# Zero-downtime certificate rotation

VALIDATOR_ID=$1
NEW_CERT="/etc/bridge/certs/validator-new.crt"
NEW_KEY="/etc/bridge/certs/validator-new.key"
CURRENT_CERT="/etc/bridge/certs/validator.crt"
CURRENT_KEY="/etc/bridge/certs/validator.key"

# 1. Generate new certificate (done by rotation script)
echo "New certificate ready at $NEW_CERT"

# 2. Configure validator to accept both old and new certificates
# (Implementation depends on your validator software)

# 3. Deploy new certificate to all validators
for i in {1..10}; do
    if [ $i -eq $VALIDATOR_ID ]; then
        continue
    fi
    
    echo "Deploying new cert to validator$i..."
    scp $NEW_CERT validator$i:/etc/bridge/certs/validator-new.crt
    scp $NEW_KEY validator$i:/etc/bridge/certs/validator-new.key
done

# 4. Wait for propagation
echo "Waiting for certificate propagation..."
sleep 60

# 5. Switch to new certificate
mv $NEW_CERT $CURRENT_CERT
mv $NEW_KEY $CURRENT_KEY

# 6. Reload validator (graceful reload, no downtime)
systemctl reload validator

# 7. Verify new certificate is in use
openssl s_client -connect localhost:9000 -showcerts < /dev/null 2>/dev/null | \
    openssl x509 -noout -dates

echo "Certificate rotation complete"
