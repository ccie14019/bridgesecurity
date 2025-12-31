# From: chapter10
# Language: bash

#!/bin/bash
# Incident response toolkit setup

# Create incident response directory
mkdir -p /opt/incident-response/{tools,logs,evidence}

# Install forensic tools
apt-get install -y \
    tcpdump \
    wireshark-cli \
    volatility \
    sleuthkit \
    autopsy \
    foremost \
    binwalk \
    strings \
    hexdump

# Install analysis tools
apt-get install -y \
    jq \
    yq \
    ripgrep \
    fd-find \
    bat \
    htop \
    iotop \
    nethogs

# Clone incident response scripts
git clone https://github.com/bridge/incident-response-scripts.git \
    /opt/incident-response/scripts

# Set up secure communication
# Install Signal, encrypted email, secure file sharing

# Document access credentials
cat > /opt/incident-response/access.md << 'EOF'
# Incident Response Access

## Critical Systems
- Validator SSH: /secure/validator-keys/
- Database: /secure/db-credentials/
- Cloud Console: /secure/cloud-access/
- Monitoring: /secure/monitoring-access/

## Communication Channels
- Primary: Signal group "IR-Team"
- Secondary: Encrypted email
- Emergency: Phone tree (see contacts.txt)

## Escalation Contacts
- CEO: +1-XXX-XXX-XXXX
- CTO: +1-XXX-XXX-XXXX
- Legal: +1-XXX-XXX-XXXX
- PR: +1-XXX-XXX-XXXX
EOF

chmod 600 /opt/incident-response/access.md
