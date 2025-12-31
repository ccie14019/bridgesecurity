# From: chapter8
# Language: python

#!/usr/bin/env python3
"""
Monitor SSL certificate expiration
"""

import ssl
import socket
from datetime import datetime, timedelta
from prometheus_client import start_http_server, Gauge
import time

# Prometheus metrics
cert_expiry_days = Gauge('ssl_cert_expiry_days', 'Days until certificate expires', ['domain'])
cert_valid = Gauge('ssl_cert_valid', 'Certificate validity (1=valid, 0=invalid)', ['domain'])

class CertificateMonitor:
    """Monitor SSL certificate expiration"""
    
    def __init__(self, domains):
        self.domains = domains
    
    def check_certificate(self, domain, port=443):
        """Check certificate for a domain"""
        try:
            # Create SSL context
            context = ssl.create_default_context()
            
            # Connect and get certificate
            with socket.create_connection((domain, port), timeout=10) as sock:
                with context.wrap_socket(sock, server_hostname=domain) as ssock:
                    cert = ssock.getpeercert()
            
            # Parse expiration date
            expiry_date = datetime.strptime(
                cert['notAfter'],
                '%b %d %H:%M:%S %Y %Z'
            )
            
            # Calculate days until expiration
            days_until_expiry = (expiry_date - datetime.now()).days
            
            # Check if certificate is valid
            is_valid = days_until_expiry > 0
            
            # Update Prometheus metrics
            cert_expiry_days.labels(domain=domain).set(days_until_expiry)
            cert_valid.labels(domain=domain).set(1 if is_valid else 0)
            
            return {
                'domain': domain,
                'valid': is_valid,
                'days_until_expiry': days_until_expiry,
                'expiry_date': expiry_date,
                'issuer': cert.get('issuer'),
                'subject': cert.get('subject')
            }
            
        except Exception as e:
            print(f"Error checking {domain}: {e}")
            cert_valid.labels(domain=domain).set(0)
            return None
    
    def monitor_all(self):
        """Monitor all domains"""
        results = []
        
        for domain in self.domains:
            result = self.check_certificate(domain)
            if result:
                results.append(result)
                
                # Print status
                status = "✓" if result['valid'] else "✗"
                days = result['days_until_expiry']
                
                if days < 0:
                    print(f"{status} {domain}: EXPIRED {abs(days)} days ago")
                elif days < 7:
                    print(f"⚠️  {domain}: Expires in {days} days")
                elif days < 30:
                    print(f"{status} {domain}: Expires in {days} days")
                else:
                    print(f"{status} {domain}: Valid for {days} days")
        
        return results
    
    def check_for_alerts(self, results):
        """Check if any certificates need attention"""
        alerts = []
        
        for result in results:
            days = result['days_until_expiry']
            domain = result['domain']
            
            if days < 0:
                alerts.append({
                    'severity': 'critical',
                    'domain': domain,
                    'message': f'Certificate EXPIRED {abs(days)} days ago'
                })
            elif days < 7:
                alerts.append({
                    'severity': 'warning',
                    'domain': domain,
                    'message': f'Certificate expires in {days} days'
                })
            elif days < 30:
                alerts.append({
                    'severity': 'info',
                    'domain': domain,
                    'message': f'Certificate expires in {days} days'
                })
        
        return alerts
    
    def send_alerts(self, alerts):
        """Send alerts for certificate issues"""
        if not alerts:
            return
        
        for alert in alerts:
            print(f"[{alert['severity'].upper()}] {alert['message']}")
            
            # Send to Slack for critical/warning
            if alert['severity'] in ['critical', 'warning']:
                self._send_slack_alert(alert)
            
            # Page for critical
            if alert['severity'] == 'critical':
                self._send_pagerduty_alert(alert)
    
    def _send_slack_alert(self, alert):
        """Send alert to Slack"""
        import requests
        
        emoji = {
            'critical': '🚨',
            'warning': '⚠️',
            'info': 'ℹ️'
        }
        
        message = {
            'text': f"{emoji[alert['severity']]} SSL Certificate Alert",
            'blocks': [
                {
                    'type': 'header',
                    'text': {
                        'type': 'plain_text',
                        'text': f"{emoji[alert['severity']]} SSL Certificate Alert"
                    }
                },
                {
                    'type': 'section',
                    'text': {
                        'type': 'mrkdwn',
                        'text': f"*Domain:* {alert['domain']}\n*Message:* {alert['message']}"
                    }
                }
            ]
        }
        
        requests.post(
            'https://hooks.slack.com/services/YOUR/WEBHOOK/URL',
            json=message
        )
    
    def _send_pagerduty_alert(self, alert):
        """Send alert to PagerDuty"""
        import requests
        
        event = {
            'routing_key': 'YOUR_PAGERDUTY_KEY',
            'event_action': 'trigger',
            'payload': {
                'summary': alert['message'],
                'severity': 'critical',
                'source': 'certificate-monitor',
                'custom_details': {
                    'domain': alert['domain']
                }
            }
        }
        
        requests.post(
            'https://events.pagerduty.com/v2/enqueue',
            json=event
        )

def main():
    # Start Prometheus metrics server
    start_http_server(9102)
    
    # Domains to monitor
    domains = [
        'api.bridge.example.com',
        'www.bridge.example.com',
        'validator1.bridge.example.com',
        'validator2.bridge.example.com',
        'validator3.bridge.example.com',
    ]
    
    monitor = CertificateMonitor(domains)
    
    print("Starting certificate monitoring...")
    
    while True:
        print(f"\n=== Certificate Check: {datetime.now()} ===\n")
        
        results = monitor.monitor_all()
        alerts = monitor.check_for_alerts(results)
        monitor.send_alerts(alerts)
        
        print(f"\nNext check in 1 hour...\n")
        time.sleep(3600)

if __name__ == '__main__':
    main()
