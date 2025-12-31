# From: chapter2
# Language: python

class DVNValidator:
    def __init__(self, validator_id, peers, threshold):
        self.validator_id = validator_id
        self.peers = peers  # List of peer validator addresses
        self.threshold = threshold  # Signatures required for consensus
        self.signature_cache = {}  # Store received signatures
        
    def process_source_event(self, event):
        """Process event from source chain"""
        # Verify event is valid
        if not self.verify_event(event):
            return
            
        # Sign the event
        signature = self.sign_event(event)
        
        # Broadcast to peers
        self.broadcast_signature(event, signature)
        
        # Store our own signature
        self.signature_cache[event.id] = [signature]
        
    def receive_signature(self, event_id, peer_id, signature):
        """Receive signature from peer validator"""
        # Verify peer is authorized
        if peer_id not in self.peers:
            return
            
        # Verify signature is valid
        if not self.verify_signature(event_id, peer_id, signature):
            return
            
        # Store signature
        if event_id not in self.signature_cache:
            self.signature_cache[event_id] = []
        self.signature_cache[event_id].append(signature)
        
        # Check if we have enough signatures
        if len(self.signature_cache[event_id]) >= self.threshold:
            self.submit_to_destination(event_id)
