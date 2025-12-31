# From: chapter9
# Language: python

#!/usr/bin/env python3
"""
Parse auditd logs for security events
"""

import re
import subprocess
from datetime import datetime
from collections import defaultdict

class AuditLogParser:
    """Parse and analyze auditd logs"""
    
    def __init__(self):
        self.events = defaultdict(list)
    
    def parse_logs(self, since='today'):
        """Parse audit logs"""
        # Query audit logs
        result = subprocess.run(
            ['ausearch', '-ts', since, '-i'],
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            return []
        
        # Parse events
        events = []
        current_event = {}
        
        for line in result.stdout.split('\n'):
            if line.startswith('----'):
                if current_event:
                    events.append(current_event)
                current_event = {}
            elif '=' in line:
                key, value = line.split('=', 1)
                current_event[key.strip()] = value.strip()
        
        if current_event:
            events.append(current_event)
        
        return events
    
    def analyze_events(self, events):
        """Analyze events for security threats"""
        threats = []
        
        # Group events by type
        by_type = defaultdict(list)
        for event in events:
            event_type = event.get('type', 'unknown')
            by_type[event_type].append(event)
        
        # Detect brute force attempts
        auth_failures = by_type.get('USER_AUTH', [])
        if len(auth_failures) > 10:
            threats.append({
                'type': 'brute_force',
                'severity': 'high',
                'count': len(auth_failures),
                'message': f'{len(auth_failures)} authentication failures detected'
            })
        
        # Detect privilege escalation
        priv_esc = by_type.get('privilege_escalation', [])
        if priv_esc:
            threats.append({
                'type': 'privilege_escalation',
                'severity': 'critical',
                'count': len(priv_esc),
                'message': f'{len(priv_esc)} privilege escalation attempts detected'
            })
        
        # Detect suspicious file modifications
        file_mods = by_type.get('bridge_config', []) + by_type.get('validator_data', [])
        if file_mods:
            threats.append({
                'type': 'file_modification',
                'severity': 'warning',
                'count': len(file_mods),
                'message': f'{len(file_mods)} critical file modifications detected'
            })
        
        return threats
    
    def generate_report(self):
        """Generate security report"""
        events = self.parse_logs()
        threats = self.analyze_events(events)
        
        print(f"\n=== Security Event Report ===")
        print(f"Generated: {datetime.now()}")
        print(f"Total Events: {len(events)}\n")
        
        if threats:
            print(f"⚠️  {len(threats)} THREATS DETECTED:\n")
            for threat in threats:
                print(f"[{threat['severity'].upper()}] {threat['type']}")
                print(f"  {threat['message']}\n")
        else:
            print("✓ No threats detected\n")

# Run analysis
if __name__ == '__main__':
    parser = AuditLogParser()
    parser.generate_report()
