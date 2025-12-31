# From: chapter6
# Language: bash

# Enable IP forwarding
echo "net.ipv4.ip_forward=1" >> /etc/sysctl.conf
sysctl -p

# Start WireGuard
wg-quick up wg0

# Enable on boot
systemctl enable wg-quick@wg0
