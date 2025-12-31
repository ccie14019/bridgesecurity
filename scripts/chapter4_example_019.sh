# From: chapter4
# Language: bash

#!/bin/bash
set -e

# Update system
apt-get update
apt-get upgrade -y

# Install dependencies
apt-get install -y \
    docker.io \
    docker-compose \
    wireguard \
    fail2ban \
    ufw \
    htop \
    iotop \
    nethogs

# Configure firewall
ufw default deny incoming
ufw default allow outgoing
ufw allow 51820/udp  # WireGuard
ufw allow from 10.0.0.0/16  # Internal network
ufw --force enable

# Configure fail2ban
cat > /etc/fail2ban/jail.local << 'EOF'
[DEFAULT]
bantime = 3600
findtime = 600
maxretry = 5

[sshd]
enabled = true
port = ssh
logpath = /var/log/auth.log
EOF

systemctl enable fail2ban
systemctl start fail2ban

# Install WireGuard for validator mesh
cat > /etc/wireguard/wg0.conf << 'EOF'
[Interface]
PrivateKey = ${WIREGUARD_PRIVATE_KEY}
Address = 10.100.0.${validator_index}/24
ListenPort = 51820

# Peer configurations will be added dynamically
EOF

# Enable IP forwarding
echo "net.ipv4.ip_forward=1" >> /etc/sysctl.conf
sysctl -p

# Start WireGuard
wg-quick up wg0
systemctl enable wg-quick@wg0

# Configure kernel parameters for DDoS resistance
cat >> /etc/sysctl.conf << 'EOF'
# Increase connection tracking table size
net.netfilter.nf_conntrack_max = 1048576

# SYN flood protection
net.ipv4.tcp_syncookies = 1
net.ipv4.tcp_max_syn_backlog = 8192
net.ipv4.tcp_synack_retries = 2

# Reduce TIME_WAIT connections
net.ipv4.tcp_fin_timeout = 15
net.ipv4.tcp_tw_reuse = 1

# Increase network buffers
net.core.rmem_max = 134217728
net.core.wmem_max = 134217728
net.ipv4.tcp_rmem = 4096 87380 67108864
net.ipv4.tcp_wmem = 4096 65536 67108864

# Enable BBR congestion control
net.core.default_qdisc = fq
net.ipv4.tcp_congestion_control = bbr
EOF

sysctl -p

# Pull and start validator container
docker pull bridge/validator:latest
docker run -d \
    --name validator \
    --restart always \
    --network host \
    -v /data/validator:/data \
    -e VALIDATOR_INDEX=${validator_index} \
    bridge/validator:latest

# Setup monitoring agent
curl -sSO https://dl.google.com/cloudagents/add-google-cloud-ops-agent-repo.sh
bash add-google-cloud-ops-agent-repo.sh --also-install

# Configure log shipping
cat > /etc/google-cloud-ops-agent/config.yaml << 'EOF'
logging:
  receivers:
    syslog:
      type: files
      include_paths:
        - /var/log/syslog
        - /var/log/auth.log
    validator:
      type: files
      include_paths:
        - /data/validator/logs/*.log
  service:
    pipelines:
      default_pipeline:
        receivers: [syslog, validator]
EOF

systemctl restart google-cloud-ops-agent

echo "Validator initialization complete"
