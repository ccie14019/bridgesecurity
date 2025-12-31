# From: chapter9
# Language: python

#!/usr/bin/env python3
"""
NetFlow analyzer for security monitoring
"""

import socket
import struct
from collections import defaultdict
from datetime import datetime
from prometheus_client import start_http_server, Counter, Gauge

# Prometheus metrics
netflow_packets = Counter('netflow_packets_total', 'Total NetFlow packets received')
netflow_flows = Counter('netflow_flows_total', 'Total flows processed')
traffic_bytes = Counter('netflow_traffic_bytes', 'Traffic in bytes', ['src', 'dst', 'protocol'])
suspicious_flows = Counter('netflow_suspicious_flows', 'Suspicious flows detected', ['reason'])

class NetFlowAnalyzer:
    """Analyze NetFlow data for security threats"""
    
    def __init__(self, listen_port=2055):
        self.listen_port = listen_port
        self.flow_cache = defaultdict(list)
        self.thresholds = {
            'bytes_per_flow': 1000000,  # 1 MB
            'packets_per_flow': 10000,
            'flows_per_src': 1000,
            'syn_flood_ratio': 0.8,
        }
    
    def start(self):
        """Start NetFlow collector"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind(('0.0.0.0', self.listen_port))
        
        print(f"NetFlow collector listening on port {self.listen_port}")
        
        while True:
            data, addr = sock.recvfrom(65535)
            self.process_netflow_packet(data)
    
    def process_netflow_packet(self, data):
        """Process NetFlow v5 packet"""
        netflow_packets.inc()
        
        # Parse NetFlow v5 header
        header = struct.unpack('!HHIIIIHH', data[:24])
        version = header[0]
        count = header[1]
        
        if version != 5:
            return
        
        # Parse flow records
        offset = 24
        for i in range(count):
            flow = self.parse_flow_record(data[offset:offset+48])
            self.analyze_flow(flow)
            offset += 48
            netflow_flows.inc()
    
    def parse_flow_record(self, data):
        """Parse NetFlow v5 flow record"""
        record = struct.unpack('!IIIHHIIIIHH', data[:44])
        
        return {
            'src_addr': socket.inet_ntoa(struct.pack('!I', record[0])),
            'dst_addr': socket.inet_ntoa(struct.pack('!I', record[1])),
            'next_hop': socket.inet_ntoa(struct.pack('!I', record[2])),
            'input_if': record[3],
            'output_if': record[4],
            'packets': record[5],
            'bytes': record[6],
            'first': record[7],
            'last': record[8],
            'src_port': record[9],
            'dst_port': record[10],
            'tcp_flags': data[44],
            'protocol': data[45],
            'tos': data[46],
        }
    
    def analyze_flow(self, flow):
        """Analyze flow for security threats"""
        src = flow['src_addr']
        dst = flow['dst_addr']
        protocol = flow['protocol']
        
        # Update metrics
        traffic_bytes.labels(
            src=src,
            dst=dst,
            protocol=protocol
        ).inc(flow['bytes'])
        
        # Cache flow for analysis
        self.flow_cache[src].append(flow)
        
        # Detect large flows (potential data exfiltration)
        if flow['bytes'] > self.thresholds['bytes_per_flow']:
            suspicious_flows.labels(reason='large_flow').inc()
            self.alert('large_flow', flow)
        
        # Detect high packet rate (potential DDoS)
        if flow['packets'] > self.thresholds['packets_per_flow']:
            suspicious_flows.labels(reason='high_packet_rate').inc()
            self.alert('high_packet_rate', flow)
        
        # Detect SYN flood
        if protocol == 6:  # TCP
            tcp_flags = flow['tcp_flags']
            if tcp_flags & 0x02 and not (tcp_flags & 0x10):  # SYN without ACK
                syn_flows = sum(1 for f in self.flow_cache[src] 
                               if f['tcp_flags'] & 0x02 and not (f['tcp_flags'] & 0x10))
                total_flows = len(self.flow_cache[src])
                
                if total_flows > 100 and syn_flows / total_flows > self.thresholds['syn_flood_ratio']:
                    suspicious_flows.labels(reason='syn_flood').inc()
                    self.alert('syn_flood', flow)
        
        # Detect port scanning
        unique_dst_ports = len(set(f['dst_port'] for f in self.flow_cache[src]))
        if unique_dst_ports > 100:
            suspicious_flows.labels(reason='port_scan').inc()
            self.alert('port_scan', flow)
        
        # Clean old flows
        if len(self.flow_cache[src]) > 10000:
            self.flow_cache[src] = self.flow_cache[src][-5000:]
    
    def alert(self, alert_type, flow):
        """Send security alert"""
        print(f"[ALERT] {alert_type}: {flow['src_addr']} -> {flow['dst_addr']}")
        
        # Send to alerting system
        # (implementation depends on your alerting infrastructure)

# Start NetFlow analyzer
if __name__ == '__main__':
    start_http_server(9103)
    analyzer = NetFlowAnalyzer()
    analyzer.start()
