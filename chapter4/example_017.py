# From: chapter4
# Language: python

#!/usr/bin/env python3
"""
Advanced DDoS detection using machine learning
Detects anomalous traffic patterns that simple thresholds miss
"""

import numpy as np
from sklearn.ensemble import IsolationForest
from prometheus_client import start_http_server, Gauge
import requests
import time
from collections import deque

# Prometheus metrics
ddos_score = Gauge('ddos_detection_score', 'DDoS detection anomaly score')
ddos_alert = Gauge('ddos_detection_alert', 'DDoS alert status (0=normal, 1=alert)')

class DDoSDetector:
    """ML-based DDoS detector"""
    
    def __init__(self, prometheus_url):
        self.prometheus_url = prometheus_url
        self.model = IsolationForest(contamination=0.1, random_state=42)
        self.history = deque(maxlen=1000)
        self.trained = False
    
    def fetch_metrics(self):
        """Fetch current metrics from Prometheus"""
        metrics = {}
        
        queries = {
            'request_rate': 'rate(http_requests_total[1m])',
            'error_rate': 'rate(http_requests_total{status=~"5.."}[1m])',
            'bandwidth': 'rate(node_network_receive_bytes_total[1m])',
            'connections': 'node_netstat_Tcp_CurrEstab',
            'cpu_usage': '100 - (avg(rate(node_cpu_seconds_total{mode="idle"}[1m])) * 100)',
        }
        
        for name, query in queries.items():
            response = requests.get(
                f'{self.prometheus_url}/api/v1/query',
                params={'query': query}
            )
            
            if response.status_code == 200:
                result = response.json()['data']['result']
                if result:
                    metrics[name] = float(result[0]['value'][1])
                else:
                    metrics[name] = 0.0
        
        return metrics
    
    def extract_features(self, metrics):
        """Extract features for ML model"""
        return np.array([
            metrics.get('request_rate', 0),
            metrics.get('error_rate', 0),
            metrics.get('bandwidth', 0),
            metrics.get('connections', 0),
            metrics.get('cpu_usage', 0),
        ]).reshape(1, -1)
    
    def train(self, samples=100):
        """Train model on normal traffic"""
        print("Training DDoS detector on normal traffic...")
        
        training_data = []
        for i in range(samples):
            metrics = self.fetch_metrics()
            features = self.extract_features(metrics)
            training_data.append(features[0])
            time.sleep(1)
        
        X = np.array(training_data)
        self.model.fit(X)
        self.trained = True
        
        print(f"Training complete with {len(training_data)} samples")
    
    def detect(self):
        """Detect DDoS attacks"""
        if not self.trained:
            print("Model not trained yet")
            return 0.0, False
        
        metrics = self.fetch_metrics()
        features = self.extract_features(metrics)
        
        # Get anomaly score (-1 = anomaly, 1 = normal)
        score = self.model.score_samples(features)[0]
        
        # Convert to 0-1 scale (higher = more anomalous)
        normalized_score = (1 - score) / 2
        
        # Alert if score exceeds threshold
        is_attack = normalized_score > 0.7
        
        # Update Prometheus metrics
        ddos_score.set(normalized_score)
        ddos_alert.set(1 if is_attack else 0)
        
        # Store in history
        self.history.append({
            'timestamp': time.time(),
            'score': normalized_score,
            'metrics': metrics,
            'is_attack': is_attack
        })
        
        return normalized_score, is_attack
    
    def get_attack_details(self):
        """Get details about detected attack"""
        if not self.history:
            return None
        
        recent = list(self.history)[-10:]
        attack_samples = [s for s in recent if s['is_attack']]
        
        if not attack_samples:
            return None
        
        # Calculate average metrics during attack
        avg_metrics = {}
        for key in attack_samples[0]['metrics'].keys():
            avg_metrics[key] = np.mean([s['metrics'][key] for s in attack_samples])
        
        return {
            'duration': len(attack_samples),
            'avg_score': np.mean([s['score'] for s in attack_samples]),
            'metrics': avg_metrics
        }

def main():
    # Start Prometheus metrics server
    start_http_server(8000)
    
    # Initialize detector
    detector = DDoSDetector('http://prometheus:9090')
    
    # Train on normal traffic
    detector.train(samples=100)
    
    print("Starting DDoS detection...")
    
    while True:
        score, is_attack = detector.detect()
        
        if is_attack:
            details = detector.get_attack_details()
            print(f"⚠️  DDoS ATTACK DETECTED!")
            print(f"   Anomaly Score: {score:.3f}")
            print(f"   Duration: {details['duration']} samples")
            print(f"   Metrics: {details['metrics']}")
            
            # Trigger automated response
            # (implement your mitigation logic here)
        else:
            print(f"✓ Normal traffic (score: {score:.3f})")
        
        time.sleep(10)

if __name__ == '__main__':
    main()
