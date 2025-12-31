# From: chapter10
# Language: bash

#!/bin/bash
# Eradicate threat from compromised validator

VALIDATOR_ID=$1

echo "Eradicating threat from validator-${VALIDATOR_ID}..."

# 1. Take validator offline
echo "Taking validator offline..."
ssh validator-${VALIDATOR_ID} "systemctl stop validator"

# 2. Scan for malware
echo "Scanning for malware..."
ssh validator-${VALIDATOR_ID} "clamscan -r / --infected --remove"

# 3. Check for backdoors
echo "Checking for backdoors..."
ssh validator-${VALIDATOR_ID} "rkhunter --check --skip-keypress"

# 4. Remove unauthorized users
echo "Checking for unauthorized users..."
ssh validator-${VALIDATOR_ID} "
    # List users
    awk -F: '\$3 >= 1000 {print \$1}' /etc/passwd > /tmp/users.txt
    
    # Compare with authorized list
    comm -23 /tmp/users.txt /opt/bridge/authorized-users.txt > /tmp/unauthorized.txt
    
    # Remove unauthorized users
    while read user; do
        userdel -r \$user
        echo &quot;Removed unauthorized user: \$user&quot;
    done < /tmp/unauthorized.txt
"

# 5. Check for unauthorized SSH keys
echo "Checking SSH keys..."
ssh validator-${VALIDATOR_ID} "
    for user in \$(ls /home); do
        if [ -f /home/\$user/.ssh/authorized_keys ]; then
            echo &quot;Checking keys for \$user&quot;
            # Compare with known good keys
            diff /home/\$user/.ssh/authorized_keys /opt/bridge/known-keys/\$user.keys
        fi
    done
"

# 6. Check for modified binaries
echo "Checking for modified binaries..."
ssh validator-${VALIDATOR_ID} "
    # Verify package integrity
    dpkg --verify
    
    # Check for suspicious SUID binaries
    find / -perm -4000 -type f 2>/dev/null > /tmp/suid-binaries.txt
    diff /tmp/suid-binaries.txt /opt/bridge/known-suid-binaries.txt
"

# 7. Restore from clean backup if needed
read -p "Restore from backup? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Restoring from backup..."
    /opt/bridge/scripts/restore-validator.sh ${VALIDATOR_ID}
fi

echo "Eradication complete for validator-${VALIDATOR_ID}"
