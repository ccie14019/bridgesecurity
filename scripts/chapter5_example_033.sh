# From: chapter5
# Language: bash

# Add anycast IP to loopback
ip addr add 203.0.113.1/32 dev lo

# Make persistent
echo "ip addr add 203.0.113.1/32 dev lo" >> /etc/rc.local
