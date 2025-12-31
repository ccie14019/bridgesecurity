# From: chapter6
# Language: bash

#!/usr/sbin/nft -f
# nftables configuration for validators

# Flush existing rules
flush ruleset

# Define variables
define MGMT_NET = 10.0.10.0/24
define VALIDATOR_VPN = 10.100.0.0/24
define API_GATEWAY = 10.0.40.0/24
define MONITORING = 10.0.60.0/24

table inet filter {
    # Rate limiting for SSH
    set ssh_ratelimit {
        type ipv4_addr
        flags timeout
        timeout 1m
    }
    
    chain input {
        type filter hook input priority 0; policy drop;
        
        # Allow loopback
        iif lo accept
        
        # Allow established connections
        ct state established,related accept
        
        # Allow WireGuard
        udp dport 51820 accept
        
        # Allow validator communication (VPN only)
        iif wg0 ip saddr $VALIDATOR_VPN tcp dport 9000 accept
        iif wg0 ip saddr $VALIDATOR_VPN udp dport 9000 accept
        
        # SSH with rate limiting
        ip saddr $MGMT_NET tcp dport 22 ct state new \
            add @ssh_ratelimit { ip saddr limit rate 3/minute } accept
        
        # Monitoring
        ip saddr $MONITORING tcp dport 9100 accept
        
        # API gateway
        ip saddr $API_GATEWAY tcp dport 8080 accept
        
        # Log and drop
        limit rate 5/minute log prefix "nftables-dropped: "
        drop
    }
    
    chain forward {
        type filter hook forward priority 0; policy drop;
    }
    
    chain output {
        type filter hook output priority 0; policy accept;
    }
}

# Save configuration
# nft list ruleset > /etc/nftables.conf
