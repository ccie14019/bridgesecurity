# From: chapter2
# Language: python

class MessageQueue:
    def __init__(self, redis_client):
        self.redis = redis_client
        
    def publish_signature(self, event_id, validator_id, signature):
        """Publish signature to queue"""
        message = {
            'event_id': event_id,
            'validator_id': validator_id,
            'signature': signature,
            'timestamp': time.time()
        }
        
        # Add to event-specific queue
        self.redis.lpush(f'event:{event_id}:signatures', json.dumps(message))
        
        # Set expiry (24 hours)
        self.redis.expire(f'event:{event_id}:signatures', 86400)
        
    def get_signatures(self, event_id):
        """Get all signatures for an event"""
        signatures = []
        
        # Read all signatures from queue
        raw_signatures = self.redis.lrange(f'event:{event_id}:signatures', 0, -1)
        
        for raw_sig in raw_signatures:
            signatures.append(json.loads(raw_sig))
            
        return signatures
