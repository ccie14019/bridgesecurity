# From: chapter11
# Language: bash

#!/bin/bash
# System hardening for production validators

set -euo pipefail

echo "Starting system hardening..."

# 1. Update system
apt-get update
apt-get upgrade -y
apt-get dist-upgrade -y
apt-get autoremove -y

# 2. Disable unnecessary services
systemctl disable bluetooth
systemctl disable cups
systemctl disable avahi-daemon
systemctl stop bluetooth
systemctl stop cups
systemctl stop avahi-daemon

# 3. Configure firewall
ufw default deny incoming
ufw default allow outgoing
ufw allow from 10.0.10.0/24 to any port 22  # SSH from management
ufw allow 51820/udp  # WireGuard
ufw enable

# 4. Harden SSH
cat >> /etc/ssh/sshd_config << 'EOF'
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
ChallengeResponseAuthentication no
UsePAM yes
X11Forwarding no
PrintMotd no
AcceptEnv LANG LC_*
Subsystem sftp /usr/lib/openssh/sftp-server
ClientAliveInterval 300
ClientAliveCountMax 2
MaxAuthTries 3
MaxSessions 2
EOF

systemctl restart sshd

# 5. Configure kernel parameters
cat >> /etc/sysctl.conf << 'EOF'
# IP forwarding
net.ipv4.ip_forward = 0
net.ipv6.conf.all.forwarding = 0

# Syn flood protection
net.ipv4.tcp_syncookies = 1
net.ipv4.tcp_max_syn_backlog = 2048
net.ipv4.tcp_synack_retries = 2
net.ipv4.tcp_syn_retries = 5

# Disable source routing
net.ipv4.conf.all.accept_source_route = 0
net.ipv6.conf.all.accept_source_route = 0

# Disable ICMP redirects
net.ipv4.conf.all.accept_redirects = 0
net.ipv6.conf.all.accept_redirects = 0
net.ipv4.conf.all.send_redirects = 0

# Enable IP spoofing protection
net.ipv4.conf.all.rp_filter = 1

# Log suspicious packets
net.ipv4.conf.all.log_martians = 1

# Ignore ICMP ping
net.ipv4.icmp_echo_ignore_all = 1

# Disable IPv6 if not used
net.ipv6.conf.all.disable_ipv6 = 1
net.ipv6.conf.default.disable_ipv6 = 1
EOF

sysctl -p

# 6. Set file permissions
chmod 700 /root
chmod 600 /etc/ssh/sshd_config
chmod 600 /etc/shadow
chmod 644 /etc/passwd

# 7. Configure password policy
cat > /etc/security/pwquality.conf << 'EOF'
minlen = 14
dcredit = -1
ucredit = -1
ocredit = -1
lcredit = -1
EOF

# 8. Enable automatic security updates
apt-get install -y unattended-upgrades
dpkg-reconfigure -plow unattended-upgrades

# 9. Install and configure fail2ban
apt-get install -y fail2ban
cat > /etc/fail2ban/jail.local << 'EOF'
[DEFAULT]
bantime = 3600
findtime = 600
maxretry = 3

[sshd]
enabled = true
port = ssh
logpath = /var/log/auth.log
EOF

systemctl enable fail2ban
systemctl start fail2ban

# 10. Configure audit logging
apt-get install -y auditd
systemctl enable auditd
systemctl start auditd

# 11. Install file integrity monitoring
apt-get install -y aide
aideinit
mv /var/lib/aide/aide.db.new /var/lib/aide/aide.db

# 12. Disable core dumps
echo "* hard core 0" >> /etc/security/limits.conf
echo "fs.suid_dumpable = 0" >> /etc/sysctl.conf
sysctl -p

# 13. Set secure umask
echo "umask 027" >> /etc/profile

# 14. Remove unnecessary packages
apt-get remove -y telnet ftp rsh-client

# 15. Configure log rotation
cat > /etc/logrotate.d/bridge << 'EOF'
/var/log/bridge/*.log {
    daily
    rotate 30
    compress
    delaycompress
    notifempty
    create 0640 bridge bridge
    sharedscripts
    postrotate
        systemctl reload validator
    endscript
}
EOF

echo "System hardening complete"
