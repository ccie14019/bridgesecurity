# From: chapter3
# Language: python

import requests
import time

class BGPMonitor:
    def __init__(self, prefixes, webhook_url):
        self.prefixes = prefixes
        self.webhook_url = webhook_url
        self.known_origins = {}  # Track legitimate origin ASes
        
    def check_prefix(self, prefix):
        """Check if prefix is being announced by unexpected AS"""
        # Query BGPmon API
        response = requests.get(
            f'https://bgpmon.net/api/v1/prefix/{prefix}'
        )
        data = response.json()
        
        # Get current origin ASes
        current_origins = set(data.get('origins', []))
        
        # Compare with known legitimate origins
        if prefix not in self.known_origins:
            self.known_origins[prefix] = current_origins
            return
            
        unexpected = current_origins - self.known_origins[prefix]
        if unexpected:
            self.alert_hijack(prefix, unexpected)
            
    def alert_hijack(self, prefix, unexpected_ases):
        """Send alert about potential hijack"""
        message = {
            'prefix': prefix,
            'unexpected_ases': list(unexpected_ases),
            'timestamp': time.time(),
            'severity': 'CRITICAL'
        }
        
        requests.post(self.webhook_url, json=message)
        
    def monitor(self):
        """Continuously monitor prefixes"""
        while True:
            for prefix in self.prefixes:
                self.check_prefix(prefix)
            time.sleep(60)  # Check every minute

# Monitor validator network
monitor = BGPMonitor(
    prefixes=['192.0.2.0/24', '198.51.100.0/24'],
    webhook_url='https://your-alerting-system.com/webhook'
)
monitor.monitor()
