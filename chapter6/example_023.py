# From: chapter6
# Language: python

#!/usr/bin/env python3
"""
Monitor network segmentation effectiveness
"""

import subprocess
import re
from collections import defaultdict
from datetime import datetime

class SegmentationMonitor:
    """Monitor network segmentation"""
    
    def __init__(self):
        self.violations = []
    
    def check_firewall_rules(self):
        """Verify firewall rules are active"""
        
        result = subprocess.run(
            ['iptables', '-L', '-n', '-v'],
            capture_output=True,
            text=True
        )
        
        rules = result.stdout
        
        # Check for default DROP policy
        if 'policy DROP' not in rules:
            self.violations.append({
                'type': 'firewall',
                'severity': 'critical',
                'message': 'Default policy is not DROP'
            })
        
        # Check for rate limiting
        if 'recent' not in rules:
            self.violations.append({
                'type': 'firewall',
                'severity': 'warning',
                'message': 'No rate limiting rules found'
            })
        
        return len(self.violations) == 0
    
    def check_vpn_connectivity(self):
        """Verify VPN mesh is operational"""
        
        result = subprocess.run(
            ['wg', 'show'],
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            self.violations.append({
                'type': 'vpn',
                'severity': 'critical',
                'message': 'WireGuard is not running'
            })
            return False
        
        # Parse peer status
        peers = re.findall(r'peer: (\w+)', result.stdout)
        
        if len(peers) < 3:
            self.violations.append({
                'type': 'vpn',
                'severity': 'warning',
                'message': f'Only {len(peers)} VPN peers connected'
            })
        
        return True
    
    def check_unauthorized_connections(self):
        """Check for unauthorized network connections"""
        
        result = subprocess.run(
            ['ss', '-tunap'],
            capture_output=True,
            text=True
        )
        
        connections = result.stdout.split('\n')
        
        # Define allowed connections
        allowed_ports = {22, 9000, 8080, 9100, 51820}
        
        for conn in connections:
            if 'ESTAB' not in conn:
                continue
            
            # Parse connection
            match = re.search(r':(\d+)\s+.*:(\d+)', conn)
            if match:
                local_port = int(match.group(1))
                remote_port = int(match.group(2))
                
                if local_port not in allowed_ports and remote_port not in allowed_ports:
                    self.violations.append({
                        'type': 'connection',
                        'severity': 'warning',
                        'message': f'Unauthorized connection on port {local_port}'
                    })
        
        return len(self.violations) == 0
    
    def check_vlan_configuration(self):
        """Verify VLAN configuration"""
        
        result = subprocess.run(
            ['ip', 'link', 'show'],
            capture_output=True,
            text=True
        )
        
        # Check for VLAN interfaces
        vlans = re.findall(r'vlan\d+', result.stdout)
        
        if len(vlans) == 0:
            self.violations.append({
                'type': 'vlan',
                'severity': 'info',
                'message': 'No VLAN interfaces found (may be using VPN only)'
            })
        
        return True
    
    def generate_report(self):
        """Generate segmentation monitoring report"""
        
        print(f"\n{'='*60}")
        print(f"Network Segmentation Report")
        print(f"Generated: {datetime.now()}")
        print(f"{'='*60}\n")
        
        # Run all checks
        self.violations = []
        
        print("Checking firewall rules...")
        self.check_firewall_rules()
        
        print("Checking VPN connectivity...")
        self.check_vpn_connectivity()
        
        print("Checking for unauthorized connections...")
        self.check_unauthorized_connections()
        
        print("Checking VLAN configuration...")
        self.check_vlan_configuration()
        
        # Report violations
        if self.violations:
            print(f"\n⚠️  {len(self.violations)} VIOLATIONS FOUND:\n")
            
            for v in self.violations:
                print(f"[{v['severity'].upper()}] {v['type']}: {v['message']}")
        else:
            print("\n✓ All segmentation checks passed")
        
        print(f"\n{'='*60}\n")

# Usage
monitor = SegmentationMonitor()
monitor.generate_report()
