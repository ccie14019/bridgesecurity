# From: chapter6
# Language: python

#!/usr/bin/env python3
"""
Monitor WireGuard mesh network health
"""

import subprocess
import re
import time
from datetime import datetime
from prometheus_client import start_http_server, Gauge

# Prometheus metrics
vpn_peer_status = Gauge('wireguard_peer_status', 'VPN peer status', ['peer'])
vpn_peer_latency = Gauge('wireguard_peer_latency', 'VPN peer latency (ms)', ['peer'])
vpn_peer_rx_bytes = Gauge('wireguard_peer_rx_bytes', 'VPN peer received bytes', ['peer'])
vpn_peer_tx_bytes = Gauge('wireguard_peer_tx_bytes', 'VPN peer transmitted bytes', ['peer'])

class WireGuardMonitor:
    """Monitor WireGuard mesh network"""
    
    def __init__(self, interface='wg0'):
        self.interface = interface
        self.peers = {}
    
    def get_peer_stats(self):
        """Get statistics for all peers"""
        result = subprocess.run(
            ['wg', 'show', self.interface, 'dump'],
            capture_output=True,
            text=True
        )
        
        peers = {}
        for line in result.stdout.strip().split('\n')[1:]:  # Skip header
            fields = line.split('\t')
            if len(fields) >= 6:
                public_key = fields[0]
                endpoint = fields[2]
                rx_bytes = int(fields[4])
                tx_bytes = int(fields[5])
                last_handshake = int(fields[3])
                
                peers[public_key] = {
                    'endpoint': endpoint,
                    'rx_bytes': rx_bytes,
                    'tx_bytes': tx_bytes,
                    'last_handshake': last_handshake,
                    'status': 'up' if last_handshake > 0 else 'down'
                }
        
        return peers
    
    def check_peer_latency(self, peer_ip):
        """Check latency to a peer"""
        try:
            result = subprocess.run(
                ['ping', '-c', '3', '-W', '1', peer_ip],
                capture_output=True,
                text=True
            )
            
            # Parse average latency
            match = re.search(r'avg = ([\d.]+)', result.stdout)
            if match:
                return float(match.group(1))
            
            return None
        except Exception:
            return None
    
    def monitor(self):
        """Monitor all peers"""
        peers = self.get_peer_stats()
        
        for public_key, stats in peers.items():
            # Update Prometheus metrics
            status_value = 1 if stats['status'] == 'up' else 0
            vpn_peer_status.labels(peer=public_key[:16]).set(status_value)
            vpn_peer_rx_bytes.labels(peer=public_key[:16]).set(stats['rx_bytes'])
            vpn_peer_tx_bytes.labels(peer=public_key[:16]).set(stats['tx_bytes'])
            
            # Check latency
            if stats['endpoint']:
                peer_ip = stats['endpoint'].split(':')[0]
                latency = self.check_peer_latency(peer_ip)
                if latency:
                    vpn_peer_latency.labels(peer=public_key[:16]).set(latency)
            
            # Log status
            print(f"[{datetime.now()}] Peer {public_key[:16]}:")
            print(f"  Status: {stats['status']}")
            print(f"  RX: {stats['rx_bytes']} bytes")
            print(f"  TX: {stats['tx_bytes']} bytes")
            print(f"  Last Handshake: {stats['last_handshake']}s ago")
            print()
    
    def detect_failures(self):
        """Detect peer failures"""
        peers = self.get_peer_stats()
        failures = []
        
        for public_key, stats in peers.items():
            # Peer is down if no handshake in last 3 minutes
            if stats['last_handshake'] > 180:
                failures.append({
                    'peer': public_key[:16],
                    'last_seen': stats['last_handshake']
                })
        
        return failures

def main():
    # Start Prometheus metrics server
    start_http_server(9101)
    
    monitor = WireGuardMonitor()
    
    print("Starting WireGuard mesh monitor...")
    
    while True:
        monitor.monitor()
        
        # Check for failures
        failures = monitor.detect_failures()
        if failures:
            print("⚠️  VPN FAILURES DETECTED:")
            for failure in failures:
                print(f"  Peer {failure['peer']} - Last seen {failure['last_seen']}s ago")
        
        time.sleep(30)

if __name__ == '__main__':
    main()
