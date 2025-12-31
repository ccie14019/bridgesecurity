# From: chapter9
# Language: python

#!/usr/bin/env python3
"""
ML-based anomaly detection for bridge monitoring
"""

import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import pandas as pd
from prometheus_client import start_http_server, Gauge
import requests
import time

# Metrics
anomaly_score = Gauge('bridge_anomaly_score', 'Anomaly score (0-1)', ['metric'])
anomaly_detected = Gauge('bridge_anomaly_detected', 'Anomaly detected (0/1)', ['metric'])

class AnomalyDetector:
    """ML-based anomaly detection"""
    
    def __init__(self, prometheus_url):
        self.prometheus_url = prometheus_url
        self.models = {}
        self.scalers = {}
        self.training_data = {}
        
        # Metrics to monitor
        self.metrics = [
            'validator_transactions_processed_total',
            'validator_api_requests_total',
            'node_cpu_seconds_total',
            'node_network_receive_bytes_total',
        ]
    
    def fetch_metric_data(self, metric, duration='1h'):
        """Fetch metric data from Prometheus"""
        query = f'rate({metric}[5m])'
        params = {
            'query': query,
            'start': f'{duration} ago',
            'end': 'now',
            'step': '60s'
        }
        
        response = requests.get(
            f'{self.prometheus_url}/api/v1/query_range',
            params=params
        )
        
        if response.status_code != 200:
            return None
        
        data = response.json()['data']['result']
        
        if not data:
            return None
        
        # Extract values
        values = [float(v[1]) for v in data[0]['values']]
        return np.array(values)
    
    def train_model(self, metric):
        """Train anomaly detection model"""
        print(f"Training model for {metric}...")
        
        # Fetch training data (last 24 hours)
        data = self.fetch_metric_data(metric, duration='24h')
        
        if data is None or len(data) < 100:
            print(f"Insufficient data for {metric}")
            return False
        
        # Reshape for sklearn
        X = data.reshape(-1, 1)
        
        # Scale data
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # Train Isolation Forest
        model = IsolationForest(
            contamination=0.1,  # Expect 10% anomalies
            random_state=42
        )
        model.fit(X_scaled)
        
        # Store model and scaler
        self.models[metric] = model
        self.scalers[metric] = scaler
        self.training_data[metric] = data
        
        print(f"Model trained for {metric}")
        return True
    
    def detect_anomaly(self, metric):
        """Detect anomalies in current data"""
        if metric not in self.models:
            return None, None
        
        # Fetch current data
        data = self.fetch_metric_data(metric, duration='5m')
        
        if data is None or len(data) == 0:
            return None, None
        
        # Use latest value
        current_value = data[-1]
        
        # Scale
        X = np.array([[current_value]])
        X_scaled = self.scalers[metric].transform(X)
        
        # Predict
        prediction = self.models[metric].predict(X_scaled)[0]
        score = self.models[metric].score_samples(X_scaled)[0]
        
        # Convert score to 0-1 range (higher = more anomalous)
        normalized_score = (1 - score) / 2
        
        is_anomaly = prediction == -1
        
        # Update metrics
        anomaly_score.labels(metric=metric).set(normalized_score)
        anomaly_detected.labels(metric=metric).set(1 if is_anomaly else 0)
        
        return is_anomaly, normalized_score
    
    def analyze_anomaly(self, metric, current_value):
        """Analyze why value is anomalous"""
        if metric not in self.training_data:
            return "Unknown"
        
        training_data = self.training_data[metric]
        mean = np.mean(training_data)
        std = np.std(training_data)
        
        if current_value > mean + 3 * std:
            return f"Value {current_value:.2f} is {((current_value - mean) / std):.1f} standard deviations above normal"
        elif current_value < mean - 3 * std:
            return f"Value {current_value:.2f} is {((mean - current_value) / std):.1f} standard deviations below normal"
        else:
            return f"Value {current_value:.2f} deviates from normal pattern"
    
    def monitor_loop(self):
        """Main monitoring loop"""
        print("Starting anomaly detection...")
        
        # Train models
        for metric in self.metrics:
            self.train_model(metric)
        
        # Monitor
        while True:
            print(f"\n=== Anomaly Detection: {time.strftime('%Y-%m-%d %H:%M:%S')} ===\n")
            
            for metric in self.metrics:
                is_anomaly, score = self.detect_anomaly(metric)
                
                if is_anomaly is None:
                    continue
                
                if is_anomaly:
                    # Get current value for analysis
                    data = self.fetch_metric_data(metric, duration='5m')
                    current_value = data[-1] if data is not None else 0
                    
                    analysis = self.analyze_anomaly(metric, current_value)
                    
                    print(f"⚠️  ANOMALY DETECTED: {metric}")
                    print(f"   Score: {score:.3f}")
                    print(f"   Analysis: {analysis}\n")
                    
                    # Send alert
                    self.send_alert(metric, score, analysis)
                else:
                    print(f"✓ {metric}: Normal (score: {score:.3f})")
            
            # Retrain models daily
            if time.localtime().tm_hour == 0:
                for metric in self.metrics:
                    self.train_model(metric)
            
            time.sleep(300)  # Check every 5 minutes
    
    def send_alert(self, metric, score, analysis):
        """Send anomaly alert"""
        message = {
            'text': f'🤖 Anomaly Detected',
            'blocks': [
                {
                    'type': 'header',
                    'text': {
                        'type': 'plain_text',
                        'text': '🤖 ML Anomaly Detection Alert'
                    }
                },
                {
                    'type': 'section',
                    'text': {
                        'type': 'mrkdwn',
                        'text': f"*Metric:* `{metric}`\n*Score:* {score:.3f}\n*Analysis:* {analysis}"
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

# Start anomaly detection
if __name__ == '__main__':
    start_http_server(9105)
    
    detector = AnomalyDetector('http://prometheus:9090')
    detector.monitor_loop()
