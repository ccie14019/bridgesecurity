# From: chapter9
# Language: python

#!/usr/bin/env python3
"""
Correlate security events from multiple sources
"""

from elasticsearch import Elasticsearch
from datetime import datetime, timedelta
from collections import defaultdict

class SecurityEventCorrelator:
    """Correlate security events"""
    
    def __init__(self, es_host='localhost:9200'):
        self.es = Elasticsearch([es_host])
    
    def query_events(self, index, query, time_range='1h'):
        """Query events from Elasticsearch"""
        body = {
            'query': {
                'bool': {
                    'must': query,
                    'filter': {
                        'range': {
                            '@timestamp': {
                                'gte': f'now-{time_range}',
                                'lte': 'now'
                            }
                        }
                    }
                }
            },
            'size': 10000
        }
        
        result = self.es.search(index=index, body=body)
        return result['hits']['hits']
    
    def detect_brute_force(self):
        """Detect brute force attacks"""
        # Query failed authentication attempts
        query = [
            {'match': {'tags': 'authentication'}},
            {'match': {'audit_type': 'USER_AUTH'}},
            {'match': {'res': 'failed'}}
        ]
        
        events = self.query_events('bridge-security-*', query)
        
        # Group by source IP
        by_ip = defaultdict(list)
        for event in events:
            source = event['_source']
            ip = source.get('addr', 'unknown')
            by_ip[ip].append(source)
        
        # Detect IPs with many failures
        threats = []
        for ip, failures in by_ip.items():
            if len(failures) > 10:
                threats.append({
                    'type': 'brute_force',
                    'severity': 'high',
                    'source_ip': ip,
                    'failure_count': len(failures),
                    'message': f'Brute force attack from {ip}: {len(failures)} failed attempts'
                })
        
        return threats
    
    def detect_data_exfiltration(self):
        """Detect potential data exfiltration"""
        # Query large outbound transfers
        query = [
            {'range': {'bytes_sent': {'gte': 100000000}}}  # > 100 MB
        ]
        
        events = self.query_events('bridge-logs-*', query)
        
        # Group by client IP
        by_ip = defaultdict(int)
        for event in events:
            source = event['_source']
            ip = source.get('client_ip', 'unknown')
            bytes_sent = int(source.get('bytes_sent', 0))
            by_ip[ip] += bytes_sent
        
        # Detect IPs with large total transfers
        threats = []
        for ip, total_bytes in by_ip.items():
            if total_bytes > 1000000000:  # > 1 GB
                threats.append({
                    'type': 'data_exfiltration',
                    'severity': 'critical',
                    'source_ip': ip,
                    'total_bytes': total_bytes,
                    'message': f'Potential data exfiltration from {ip}: {total_bytes / 1000000000:.2f} GB transferred'
                })
        
        return threats
    
    def detect_privilege_escalation(self):
        """Detect privilege escalation attempts"""
        query = [
            {'match': {'tags': 'privilege_escalation'}}
        ]
        
        events = self.query_events('bridge-security-*', query)
        
        if len(events) > 0:
            return [{
                'type': 'privilege_escalation',
                'severity': 'critical',
                'event_count': len(events),
                'message': f'{len(events)} privilege escalation attempts detected'
            }]
        
        return []
    
    def detect_anomalous_api_usage(self):
        """Detect anomalous API usage patterns"""
        # Query API requests
        query = [
            {'exists': {'field': 'request'}}
        ]
        
        events = self.query_events('bridge-logs-*', query)
        
        # Analyze request patterns
        by_ip = defaultdict(lambda: {'count': 0, 'endpoints': set()})
        for event in events:
            source = event['_source']
            ip = source.get('client_ip', 'unknown')
            request = source.get('request', '')
            
            by_ip[ip]['count'] += 1
            by_ip[ip]['endpoints'].add(request)
        
        # Detect anomalies
        threats = []
        for ip, stats in by_ip.items():
            # High request rate
            if stats['count'] > 10000:
                threats.append({
                    'type': 'api_abuse',
                    'severity': 'warning',
                    'source_ip': ip,
                    'request_count': stats['count'],
                    'message': f'High API request rate from {ip}: {stats["count"]} requests'
                })
            
            # Endpoint enumeration
            if len(stats['endpoints']) > 100:
                threats.append({
                    'type': 'endpoint_enumeration',
                    'severity': 'warning',
                    'source_ip': ip,
                    'endpoint_count': len(stats['endpoints']),
                    'message': f'Endpoint enumeration from {ip}: {len(stats["endpoints"])} unique endpoints'
                })
        
        return threats
    
    def correlate_events(self):
        """Correlate all security events"""
        print(f"\n=== Security Event Correlation ===")
        print(f"Time: {datetime.now()}\n")
        
        all_threats = []
        
        # Run all detection methods
        detectors = [
            ('Brute Force', self.detect_brute_force),
            ('Data Exfiltration', self.detect_data_exfiltration),
            ('Privilege Escalation', self.detect_privilege_escalation),
            ('API Abuse', self.detect_anomalous_api_usage),
        ]
        
        for name, detector in detectors:
            print(f"Checking for {name}...")
            threats = detector()
            all_threats.extend(threats)
            print(f"  Found {len(threats)} threats\n")
        
        # Report threats
        if all_threats:
            print(f"⚠️  {len(all_threats)} THREATS DETECTED:\n")
            
            for threat in sorted(all_threats, key=lambda x: x['severity'], reverse=True):
                print(f"[{threat['severity'].upper()}] {threat['type']}")
                print(f"  {threat['message']}\n")
                
                # Send alert for critical threats
                if threat['severity'] == 'critical':
                    self.send_alert(threat)
        else:
            print("✓ No threats detected\n")
        
        return all_threats
    
    def send_alert(self, threat):
        """Send alert for threat"""
        import requests
        
        message = {
            'text': f'🚨 Security Threat Detected',
            'blocks': [
                {
                    'type': 'header',
                    'text': {
                        'type': 'plain_text',
                        'text': f'🚨 {threat["type"].replace("_", " ").title()}'
                    }
                },
                {
                    'type': 'section',
                    'text': {
                        'type': 'mrkdwn',
                        'text': f"*Severity:* {threat['severity'].upper()}\n*Message:* {threat['message']}"
                    }
                }
            ]
        }
        
        try:
            requests.post(
                'https://hooks.slack.com/services/YOUR/WEBHOOK/URL',
                json=message
            )
        except Exception as e:
            print(f"Failed to send alert: {e}")

# Run correlation
if __name__ == '__main__':
    correlator = SecurityEventCorrelator()
    
    # Run continuously
    while True:
        correlator.correlate_events()
        time.sleep(300)  # Every 5 minutes
