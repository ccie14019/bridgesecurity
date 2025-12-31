# From: chapter6
# Language: bash

#!/bin/bash
# Comprehensive iptables firewall for validators

# Flush existing rules
iptables -F
iptables -X
iptables -t nat -F
iptables -t nat -X
iptables -t mangle -F
iptables -t mangle -X

# Set default policies
iptables -P INPUT DROP
iptables -P FORWARD DROP
iptables -P OUTPUT ACCEPT

# Allow loopback
iptables -A INPUT -i lo -j ACCEPT

# Allow established connections
iptables -A INPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT

# Allow WireGuard VPN
iptables -A INPUT -p udp --dport 51820 -j ACCEPT

# Allow validator-to-validator communication (via VPN only)
iptables -A INPUT -i wg0 -s 10.100.0.0/24 -p tcp --dport 9000 -j ACCEPT
iptables -A INPUT -i wg0 -s 10.100.0.0/24 -p udp --dport 9000 -j ACCEPT

# Allow SSH from management network only
iptables -A INPUT -s 10.0.10.0/24 -p tcp --dport 22 -j ACCEPT

# Allow monitoring (Prometheus)
iptables -A INPUT -s 10.0.60.0/24 -p tcp --dport 9100 -j ACCEPT

# Allow API gateway to validator API
iptables -A INPUT -s 10.0.40.0/24 -p tcp --dport 8080 -j ACCEPT

# Rate limiting for SSH (prevent brute force)
iptables -A INPUT -p tcp --dport 22 -m conntrack --ctstate NEW -m recent --set
iptables -A INPUT -p tcp --dport 22 -m conntrack --ctstate NEW -m recent --update --seconds 60 --hitcount 4 -j DROP

# Log dropped packets
iptables -A INPUT -m limit --limit 5/min -j LOG --log-prefix "iptables-dropped: " --log-level 7

# Drop everything else
iptables -A INPUT -j DROP

# Save rules
iptables-save > /etc/iptables/rules.v4

echo "Firewall configured successfully"
