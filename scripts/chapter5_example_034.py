# From: chapter5
# Language: python

#!/usr/bin/env python3
"""
DNS query monitoring and anomaly detection
"""

import dns.message
import dns.query
from collections import defaultdict, deque
from datetime import datetime, timedelta
import time

class DNSMonitor:
    """Monitor DNS queries for anomalies"""
    
    def __init__(self):
        self.query_counts = defaultdict(int)
        self.query_history = deque(maxlen=10000)
        self.alerts = []
    
    def log_query(self, query_name, query_type, source_ip):
        """Log a DNS query"""
        timestamp = datetime.now()
        
        self.query_history.append({
            'timestamp': timestamp,
            'name': query_name,
            'type': query_type,
            'source': source_ip
        })
        
        # Update counters
        self.query_counts[source_ip] += 1
        self.query_counts[f"type:{query_type}"] += 1
        self.query_counts[f"name:{query_name}"] += 1
    
    def detect_anomalies(self):
        """Detect anomalous query patterns"""
        now = datetime.now()
        recent = [q for q in self.query_history 
                  if now - q['timestamp'] < timedelta(minutes=5)]
        
        if not recent:
            return []
        
        anomalies = []
        
        # Check for high query rate from single IP
        ip_counts = defaultdict(int)
        for q in recent:
            ip_counts[q['source']] += 1
        
        for ip, count in ip_counts.items():
            if count > 1000:  # More than 1000 queries in 5 minutes
                anomalies.append({
                    'type': 'high_query_rate',
                    'source': ip,
                    'count': count,
                    'severity': 'high'
                })
        
        # Check for ANY query flood
        any_queries = [q for q in recent if q['type'] == 'ANY']
        if len(any_queries) > 100:
            anomalies.append({
                'type': 'any_query_flood',
                'count': len(any_queries),
                'severity': 'critical'
            })
        
        # Check for NXDOMAIN flood
        # (would need to track responses, not just queries)
        
        # Check for subdomain enumeration
        domain_queries = defaultdict(list)
        for q in recent:
            base_domain = '.'.join(q['name'].split('.')[-2:])
            domain_queries[base_domain].append(q['name'])
        
        for domain, names in domain_queries.items():
            unique_subdomains = len(set(names))
            if unique_subdomains > 100:
                anomalies.append({
                    'type': 'subdomain_enumeration',
                    'domain': domain,
                    'count': unique_subdomains,
                    'severity': 'medium'
                })
        
        return anomalies
    
    def generate_report(self):
        """Generate monitoring report"""
        now = datetime.now()
        recent = [q for q in self.query_history 
                  if now - q['timestamp'] < timedelta(hours=1)]
        
        # Query rate
        qps = len(recent) / 3600
        
        # Top queried names
        name_counts = defaultdict(int)
        for q in recent:
            name_counts[q['name']] += 1
        top_names = sorted(name_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        
        # Top query types
        type_counts = defaultdict(int)
        for q in recent:
            type_counts[q['type']] += 1
        
        # Top source IPs
        ip_counts = defaultdict(int)
        for q in recent:
            ip_counts[q['source']] += 1
        top_ips = sorted(ip_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        
        report = f"""
DNS Monitoring Report
Generated: {now}

Query Statistics (Last Hour):
  Total Queries: {len(recent)}
  Queries/Second: {qps:.2f}

Top Queried Names:
"""
        for name, count in top_names:
            report += f"  {name}: {count}\n"
        
        report += "\nQuery Type Distribution:\n"
        for qtype, count in sorted(type_counts.items(), key=lambda x: x[1], reverse=True):
            report += f"  {qtype}: {count}\n"
        
        report += "\nTop Source IPs:\n"
        for ip, count in top_ips:
            report += f"  {ip}: {count}\n"
        
        # Check for anomalies
        anomalies = self.detect_anomalies()
        if anomalies:
            report += "\n⚠️  ANOMALIES DETECTED:\n"
            for anomaly in anomalies:
                report += f"  [{anomaly['severity'].upper()}] {anomaly['type']}\n"
                for key, value in anomaly.items():
                    if key not in ['type', 'severity']:
                        report += f"    {key}: {value}\n"
        
        return report

# Usage
monitor = DNSMonitor()

# In your DNS server, log each query
# monitor.log_query(query_name, query_type, source_ip)

# Periodically check for anomalies
while True:
    anomalies = monitor.detect_anomalies()
    if anomalies:
        print("⚠️  DNS Anomalies Detected!")
        for anomaly in anomalies:
            print(f"  {anomaly}")
    
    time.sleep(60)
