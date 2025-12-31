# From: chapter2
# Language: python

class ConsensusManager:
    def __init__(self, validators, timeout=30):
        self.validators = validators
        self.timeout = timeout
        self.latency_map = self.measure_latencies()
        
    def measure_latencies(self):
        """Measure latency to each validator"""
        latencies = {}
        for validator in self.validators:
            latencies[validator.id] = self.ping(validator.address)
        return latencies
        
    def adjust_timeout(self, validator_id):
        """Adjust timeout based on validator latency"""
        base_latency = self.latency_map.get(validator_id, 0)
        # Add 3x latency for safety margin
        adjusted_timeout = self.timeout + (base_latency * 3)
        return adjusted_timeout
