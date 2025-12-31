# From: chapter9
# Language: python

#!/usr/bin/env python3
"""
Validator application with security metrics
"""

from prometheus_client import start_http_server, Counter, Histogram, Gauge
import time
import random

# Metrics
transactions_processed = Counter('validator_transactions_processed_total', 'Total transactions processed')
transactions_failed = Counter('validator_transactions_failed_total', 'Failed transactions', ['reason'])
transaction_validation_time = Histogram('validator_transaction_validation_seconds', 'Transaction validation time')
consensus_participation = Gauge('validator_consensus_participation', 'Consensus participation (0-1)')
api_requests = Counter('validator_api_requests_total', 'API requests', ['endpoint', 'status'])
api_latency = Histogram('validator_api_latency_seconds', 'API latency', ['endpoint'])
active_connections = Gauge('validator_active_connections', 'Active connections')
queue_depth = Gauge('validator_queue_depth', 'Transaction queue depth')

class Validator:
    """Validator with security monitoring"""
    
    def __init__(self):
        self.transaction_queue = []
        self.connections = set()
    
    def process_transaction(self, transaction):
        """Process a transaction with metrics"""
        start_time = time.time()
        
        try:
            # Validate transaction
            if not self.validate_transaction(transaction):
                transactions_failed.labels(reason='invalid').inc()
                return False
            
            # Process transaction
            self.execute_transaction(transaction)
            
            # Record metrics
            transactions_processed.inc()
            validation_time = time.time() - start_time
            transaction_validation_time.observe(validation_time)
            
            return True
            
        except Exception as e:
            transactions_failed.labels(reason='error').inc()
            return False
    
    def validate_transaction(self, transaction):
        """Validate transaction"""
        # Validation logic
        time.sleep(random.uniform(0.01, 0.1))  # Simulate validation
        return random.random() > 0.05  # 95% success rate
    
    def execute_transaction(self, transaction):
        """Execute transaction"""
        # Execution logic
        pass
    
    def participate_in_consensus(self):
        """Participate in consensus"""
        # Consensus logic
        participation = random.uniform(0.9, 1.0)
        consensus_participation.set(participation)
    
    def handle_api_request(self, endpoint):
        """Handle API request with metrics"""
        start_time = time.time()
        
        try:
            # Process request
            result = self.process_api_request(endpoint)
            
            # Record metrics
            api_requests.labels(endpoint=endpoint, status='success').inc()
            latency = time.time() - start_time
            api_latency.labels(endpoint=endpoint).observe(latency)
            
            return result
            
        except Exception as e:
            api_requests.labels(endpoint=endpoint, status='error').inc()
            raise
    
    def process_api_request(self, endpoint):
        """Process API request"""
        time.sleep(random.uniform(0.01, 0.05))
        return {'status': 'ok'}
    
    def update_metrics(self):
        """Update gauge metrics"""
        active_connections.set(len(self.connections))
        queue_depth.set(len(self.transaction_queue))

# Start metrics server
if __name__ == '__main__':
    start_http_server(8080)
    
    validator = Validator()
    
    # Simulate validator operation
    while True:
        # Process transactions
        for _ in range(random.randint(10, 50)):
            transaction = {'id': random.randint(1, 1000000)}
            validator.process_transaction(transaction)
        
        # Participate in consensus
        validator.participate_in_consensus()
        
        # Handle API requests
        for _ in range(random.randint(5, 20)):
            endpoint = random.choice(['/balance', '/transfer', '/status'])
            validator.handle_api_request(endpoint)
        
        # Update metrics
        validator.update_metrics()
        
        time.sleep(1)
