# From: chapter3
# Language: python

#!/usr/bin/env python3
from exabgp.reactor.api import API
import json

class BGPMonitor:
    def __init__(self):
        self.routes = {}
        self.api = API()
        
    def process_update(self, update):
        """Process BGP update message"""
        if update['type'] == 'update':
            prefix = update['neighbor']['message']['update']['announce']['ipv4 unicast']
            
            for prefix, attributes in prefix.items():
                origin_as = attributes['as-path'][-1]
                
                # Check if this is a new origin for this prefix
                if prefix in self.routes:
                    if origin_as not in self.routes[prefix]:
                        self.alert_new_origin(prefix, origin_as)
                        
                # Store route
                if prefix not in self.routes:
                    self.routes[prefix] = set()
                self.routes[prefix].add(origin_as)
                
    def alert_new_origin(self, prefix, origin_as):
        """Alert on new origin AS for prefix"""
        print(f"ALERT: New origin AS {origin_as} for prefix {prefix}")
        # Send to alerting system
        
    def run(self):
        """Run monitoring loop"""
        while True:
            update = self.api.get_update()
            if update:
                self.process_update(update)

if __name__ == '__main__':
    monitor = BGPMonitor()
    monitor.run()
