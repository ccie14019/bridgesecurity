# From: chapter4
# Language: python

#!/usr/bin/env python3
"""
Application-level rate limiting with Redis
Implements token bucket algorithm for smooth rate limiting
"""

import redis
import time
from functools import wraps
from flask import Flask, request, jsonify

app = Flask(__name__)
redis_client = redis.Redis(host='localhost', port=6379, db=0)

class RateLimiter:
    """Token bucket rate limiter using Redis"""
    
    def __init__(self, redis_client):
        self.redis = redis_client
    
    def is_allowed(self, key, rate, capacity):
        """
        Check if request is allowed under rate limit
        
        Args:
            key: Unique identifier (e.g., IP address, user ID)
            rate: Tokens added per second
            capacity: Maximum tokens in bucket
        
        Returns:
            (allowed, retry_after)
        """
        now = time.time()
        bucket_key = f"ratelimit:{key}"
        
        # Get current bucket state
        pipe = self.redis.pipeline()
        pipe.hget(bucket_key, 'tokens')
        pipe.hget(bucket_key, 'last_update')
        tokens, last_update = pipe.execute()
        
        # Initialize if first request
        if tokens is None:
            tokens = capacity
            last_update = now
        else:
            tokens = float(tokens)
            last_update = float(last_update)
        
        # Add tokens based on time elapsed
        elapsed = now - last_update
        tokens = min(capacity, tokens + elapsed * rate)
        
        # Check if request can be served
        if tokens >= 1:
            tokens -= 1
            allowed = True
            retry_after = 0
        else:
            allowed = False
            retry_after = (1 - tokens) / rate
        
        # Update bucket state
        pipe = self.redis.pipeline()
        pipe.hset(bucket_key, 'tokens', tokens)
        pipe.hset(bucket_key, 'last_update', now)
        pipe.expire(bucket_key, int(capacity / rate) + 60)
        pipe.execute()
        
        return allowed, retry_after

limiter = RateLimiter(redis_client)

def rate_limit(rate=10, capacity=100):
    """
    Decorator for rate limiting endpoints
    
    Args:
        rate: Tokens per second
        capacity: Maximum burst size
    """
    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            # Use IP address as key (or user ID if authenticated)
            key = request.remote_addr
            
            allowed, retry_after = limiter.is_allowed(key, rate, capacity)
            
            if not allowed:
                return jsonify({
                    'error': 'Rate limit exceeded',
                    'retry_after': retry_after
                }), 429
            
            return f(*args, **kwargs)
        return wrapped
    return decorator

# Example endpoints with different rate limits

@app.route('/api/balance', methods=['GET'])
@rate_limit(rate=100, capacity=200)  # 100 req/s, burst of 200
def get_balance():
    """Get account balance - high rate limit"""
    return jsonify({'balance': 1000})

@app.route('/api/transfer', methods=['POST'])
@rate_limit(rate=10, capacity=20)  # 10 req/s, burst of 20
def transfer():
    """Initiate transfer - moderate rate limit"""
    return jsonify({'status': 'pending'})

@app.route('/api/query', methods=['POST'])
@rate_limit(rate=1, capacity=5)  # 1 req/s, burst of 5
def complex_query():
    """Complex query - low rate limit"""
    return jsonify({'results': []})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
