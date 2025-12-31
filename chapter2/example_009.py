# From: chapter2
# Language: python

class RedundantMessageQueue:
    def __init__(self, primary, secondary):
        self.primary = primary
        self.secondary = secondary
        self.use_primary = True
        
    def publish(self, message):
        """Publish to both queues"""
        try:
            self.primary.publish(message)
        except Exception as e:
            logger.error(f"Primary queue failed: {e}")
            self.use_primary = False
            
        try:
            self.secondary.publish(message)
        except Exception as e:
            logger.error(f"Secondary queue failed: {e}")
            
    def consume(self):
        """Consume from active queue"""
        if self.use_primary:
            try:
                return self.primary.consume()
            except Exception:
                self.use_primary = False
                
        return self.secondary.consume()
