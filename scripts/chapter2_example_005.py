# From: chapter2
# Language: python

class RPC Manager:
    def __init__(self, endpoints):
        self.endpoints = endpoints
        self.current_index = 0
        self.failure_counts = {ep: 0 for ep in endpoints}
        
    def call(self, method, params):
        """Call RPC with automatic failover"""
        max_attempts = len(self.endpoints)
        
        for attempt in range(max_attempts):
            endpoint = self.endpoints[self.current_index]
            
            try:
                result = self.make_request(endpoint, method, params)
                # Reset failure count on success
                self.failure_counts[endpoint] = 0
                return result
                
            except Exception as e:
                # Increment failure count
                self.failure_counts[endpoint] += 1
                
                # Log the failure
                logger.error(f"RPC call failed on {endpoint}: {e}")
                
                # Move to next endpoint
                self.current_index = (self.current_index + 1) % len(self.endpoints)
                
                # If this was the last attempt, raise
                if attempt == max_attempts - 1:
                    raise
                    
        def get_health(self):
            """Get health status of all endpoints"""
            return {
                ep: {
                    'failures': self.failure_counts[ep],
                    'healthy': self.failure_counts[ep] < 3
                }
                for ep in self.endpoints
            }
