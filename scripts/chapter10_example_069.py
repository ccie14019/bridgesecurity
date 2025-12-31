# From: chapter10
# Language: python

#!/usr/bin/env python3
"""
Automated containment procedures
"""

import subprocess
import time
from datetime import datetime

class ContainmentEngine:
    """Automate containment actions"""
    
    def __init__(self):
        self.actions_taken = []
    
    def isolate_validator(self, validator_id):
        """Isolate validator from network"""
        print(f"Isolating validator-{validator_id}...")
        
        # Block all traffic except from incident response team
        subprocess.run([
            'ssh', f'validator-{validator_id}',
            'iptables -P INPUT DROP; iptables -P OUTPUT DROP; iptables -P FORWARD DROP'
        ])
        
        # Allow SSH from IR team
        subprocess.run([
            'ssh', f'validator-{validator_id}',
            'iptables -A INPUT -s 10.0.10.0/24 -p tcp --dport 22 -j ACCEPT'
        ])
        
        self.log_action(f"Isolated validator-{validator_id}")
    
    def capture_memory_dump(self, validator_id):
        """Capture memory dump for forensics"""
        print(f"Capturing memory dump from validator-{validator_id}...")
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        dump_file = f"/evidence/validator-{validator_id}_mem_{timestamp}.dump"
        
        # Use LiME (Linux Memory Extractor)
        subprocess.run([
            'ssh', f'validator-{validator_id}',
            f'insmod /opt/lime/lime.ko "path={dump_file} format=raw"'
        ])
        
        # Copy to forensic server
        subprocess.run([
            'scp', f'validator-{validator_id}:{dump_file}',
            f'/opt/incident-response/evidence/'
        ])
        
        self.log_action(f"Memory dump captured: {dump_file}")
    
    def preserve_logs(self, validator_id):
        """Preserve all logs"""
        print(f"Preserving logs from validator-{validator_id}...")
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        log_archive = f"/evidence/validator-{validator_id}_logs_{timestamp}.tar.gz"
        
        # Archive logs
        subprocess.run([
            'ssh', f'validator-{validator_id}',
            f'tar czf {log_archive} /var/log /data/validator/logs'
        ])
        
        # Copy to forensic server
        subprocess.run([
            'scp', f'validator-{validator_id}:{log_archive}',
            f'/opt/incident-response/evidence/'
        ])
        
        self.log_action(f"Logs preserved: {log_archive}")
    
    def rotate_keys(self, validator_id):
        """Rotate validator keys"""
        print(f"Rotating keys for validator-{validator_id}...")
        
        # Generate new keys
        subprocess.run([
            '/opt/bridge/scripts/generate-validator-keys.sh',
            validator_id
        ])
        
        # Deploy new keys
        subprocess.run([
            '/opt/bridge/scripts/deploy-validator-keys.sh',
            validator_id
        ])
        
        # Revoke old keys
        subprocess.run([
            '/opt/bridge/scripts/revoke-validator-keys.sh',
            validator_id
        ])
        
        self.log_action(f"Keys rotated for validator-{validator_id}")
    
    def block_ip_address(self, ip_address):
        """Block malicious IP across all systems"""
        print(f"Blocking IP address: {ip_address}...")
        
        # Update firewall rules on all validators
        for i in range(1, 11):
            subprocess.run([
                'ssh', f'validator-{i}',
                f'iptables -A INPUT -s {ip_address} -j DROP'
            ])
        
        # Update cloud firewall
        subprocess.run([
            'aws', 'ec2', 'authorize-security-group-ingress',
            '--group-id', 'sg-xxxxx',
            '--protocol', 'all',
            '--cidr', f'{ip_address}/32',
            '--port', '-1',
            '--rule-action', 'deny'
        ])
        
        self.log_action(f"Blocked IP: {ip_address}")
    
    def enable_enhanced_monitoring(self, validator_id):
        """Enable enhanced monitoring"""
        print(f"Enabling enhanced monitoring for validator-{validator_id}...")
        
        # Increase log verbosity
        subprocess.run([
            'ssh', f'validator-{validator_id}',
            'sed -i "s/LOG_LEVEL=INFO/LOG_LEVEL=DEBUG/" /etc/validator/config'
        ])
        
        # Enable packet capture
        subprocess.run([
            'ssh', f'validator-{validator_id}',
            'tcpdump -i any -w /tmp/capture.pcap &'
        ])
        
        self.log_action(f"Enhanced monitoring enabled for validator-{validator_id}")
    
    def pause_bridge_operations(self):
        """Pause bridge operations (emergency only)"""
        print("⚠️  PAUSING BRIDGE OPERATIONS...")
        
        # Set bridge to maintenance mode
        subprocess.run([
            '/opt/bridge/scripts/maintenance-mode.sh', 'enable'
        ])
        
        # Stop accepting new transactions
        subprocess.run([
            '/opt/bridge/scripts/pause-transactions.sh'
        ])
        
        self.log_action("Bridge operations paused")
    
    def log_action(self, action):
        """Log containment action"""
        timestamp = datetime.now().isoformat()
        self.actions_taken.append({
            'timestamp': timestamp,
            'action': action
        })
        
        # Write to incident log
        with open('/opt/incident-response/logs/containment.log', 'a') as f:
            f.write(f"{timestamp} - {action}\n")
    
    def generate_report(self):
        """Generate containment report"""
        print("\n=== Containment Actions Report ===\n")
        for action in self.actions_taken:
            print(f"{action['timestamp']} - {action['action']}")

# Example: Respond to validator compromise
if __name__ == '__main__':
    engine = ContainmentEngine()
    
    # Validator 3 compromised
    validator_id = 3
    
    print(f"🚨 RESPONDING TO VALIDATOR-{validator_id} COMPROMISE\n")
    
    # Immediate containment
    engine.isolate_validator(validator_id)
    engine.capture_memory_dump(validator_id)
    engine.preserve_logs(validator_id)
    
    # Rotate keys
    engine.rotate_keys(validator_id)
    
    # Block attacker IP
    engine.block_ip_address("198.51.100.123")
    
    # Enhanced monitoring
    engine.enable_enhanced_monitoring(validator_id)
    
    # Generate report
    engine.generate_report()
