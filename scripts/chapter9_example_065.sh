# From: chapter9
# Language: bash

#!/bin/bash
# Configure auditd for security monitoring

# Install auditd
apt-get install -y auditd audispd-plugins

# Configure audit rules
cat > /etc/audit/rules.d/bridge-security.rules << 'EOF'
# Delete all existing rules
-D

# Buffer size
-b 8192

# Failure mode (0=silent 1=printk 2=panic)
-f 1

# Monitor authentication
-w /etc/passwd -p wa -k identity
-w /etc/group -p wa -k identity
-w /etc/shadow -p wa -k identity
-w /etc/sudoers -p wa -k identity

# Monitor validator files
-w /etc/bridge/ -p wa -k bridge_config
-w /data/validator/ -p wa -k validator_data

# Monitor certificate files
-w /etc/letsencrypt/ -p wa -k certificates
-w /etc/bridge-ca/ -p wa -k certificates

# Monitor system binaries
-w /usr/bin/ -p wa -k binaries
-w /usr/sbin/ -p wa -k binaries

# Monitor network configuration
-w /etc/network/ -p wa -k network
-w /etc/wireguard/ -p wa -k network

# Monitor privilege escalation
-a always,exit -F arch=b64 -S setuid -S setgid -S setreuid -S setregid -k privilege_escalation
-a always,exit -F arch=b32 -S setuid -S setgid -S setreuid -S setregid -k privilege_escalation

# Monitor process execution
-a always,exit -F arch=b64 -S execve -k process_execution
-a always,exit -F arch=b32 -S execve -k process_execution

# Monitor file deletion
-a always,exit -F arch=b64 -S unlink -S unlinkat -S rename -S renameat -k file_deletion
-a always,exit -F arch=b32 -S unlink -S unlinkat -S rename -S renameat -k file_deletion

# Make configuration immutable
-e 2
EOF

# Restart auditd
service auditd restart

# Verify rules
auditctl -l
