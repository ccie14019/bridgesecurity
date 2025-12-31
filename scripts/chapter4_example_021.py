# From: chapter4
# Language: python

#!/usr/bin/env python3
"""
Adaptive rate limiting that adjusts based on system load
"""

import psutil
import redis
from datetime import datetime, timedelta

class AdaptiveRateLimiter:
    """Rate limiter that adapts to system load"""
    
    def __init__(self, redis_client):
        self.redis = redis_client
        self.base_rate = 100  # Base rate under normal conditions
        self.min_rate = 10    # Minimum rate under high load
        self.max_rate = 200   # Maximum rate under low load
    
    def get_system_load(self):
        """Calculate current system load factor (0-1)"""
        cpu_percent = psutil.cpu_percent(interval=1)
        memory_percent = psutil.virtual_memory().percent
        
        # Combine CPU and memory into load factor
        load_factor = max(cpu_percent, memory_percent) / 100.0
        return load_factor
    
    def get_current_rate(self):
        """Calculate current rate limit based on system load"""
        load = self.get_system_load()
        
        if load < 0.5:
            # Low load: increase rate limit
            rate = self.base_rate + (self.max_rate - self.base_rate) * (0.5 - load) / 0.5
        elif load < 0.8:
            # Normal load: use base rate
            rate = self.base_rate
        else:
            # High load: decrease rate limit
            rate = self.base_rate - (self.base_rate - self.min_rate) * (load - 0.8) / 0.2
        
        return int(rate)
    
    def is_allowed(self, key):
        """Check if request is allowed under adaptive rate limit"""
        current_rate = self.get_current_rate()
        
        # Store current rate for monitoring
        self.redis.setex(
            'adaptive_rate:current',
            60,
            current_rate
        )
        
        # Use token bucket with current rate
        # (implementation similar to previous example)
        pass

# Usage
limiter = AdaptiveRateLimiter(redis_client)

@app.before_request
def check_rate_limit():
    if not limiter.is_allowed(request.remote_addr):
        return jsonify({'error': 'Rate limit exceeded'}), 429
