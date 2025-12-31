# From: chapter7
# Language: python

#!/usr/bin/env python3
"""
Raft consensus with regional optimization
"""

import time
import random
from enum import Enum

class NodeState(Enum):
    FOLLOWER = 1
    CANDIDATE = 2
    LEADER = 3

class RaftNode:
    """Raft node with regional awareness"""
    
    def __init__(self, node_id, region, peers):
        self.node_id = node_id
        self.region = region
        self.peers = peers
        self.state = NodeState.FOLLOWER
        
        # Raft state
        self.current_term = 0
        self.voted_for = None
        self.log = []
        
        # Regional optimization
        self.regional_peers = [p for p in peers if p['region'] == region]
        self.remote_peers = [p for p in peers if p['region'] != region]
        
        # Timeouts (adjusted for region)
        self.election_timeout = self._calculate_election_timeout()
        self.heartbeat_interval = 50  # ms
        
    def _calculate_election_timeout(self):
        """Calculate election timeout based on region"""
        base_timeout = 150  # ms
        
        # Increase timeout if we have remote peers
        if self.remote_peers:
            # Add latency buffer for remote peers
            max_latency = max(p.get('latency', 0) for p in self.remote_peers)
            base_timeout += max_latency * 2
        
        # Randomize to prevent split votes
        return base_timeout + random.randint(0, 150)
    
    def start_election(self):
        """Start leader election"""
        self.state = NodeState.CANDIDATE
        self.current_term += 1
        self.voted_for = self.node_id
        
        votes = 1  # Vote for self
        
        # Request votes from regional peers first (lower latency)
        for peer in self.regional_peers:
            if self._request_vote(peer):
                votes += 1
        
        # Then request from remote peers
        for peer in self.remote_peers:
            if self._request_vote(peer):
                votes += 1
        
        # Check if we have majority
        if votes > len(self.peers) / 2:
            self.become_leader()
    
    def become_leader(self):
        """Become leader"""
        self.state = NodeState.LEADER
        print(f"Node {self.node_id} ({self.region}) became leader in term {self.current_term}")
        
        # Start sending heartbeats
        self._send_heartbeats()
    
    def _send_heartbeats(self):
        """Send heartbeats to all peers"""
        # Send to regional peers more frequently
        for peer in self.regional_peers:
            self._send_append_entries(peer)
        
        # Send to remote peers less frequently to reduce bandwidth
        for peer in self.remote_peers:
            self._send_append_entries(peer)
    
    def _request_vote(self, peer):
        """Request vote from peer"""
        # Simulate network request
        latency = peer.get('latency', 10)
        time.sleep(latency / 1000.0)
        
        # Simplified vote logic
        return random.random() > 0.3
    
    def _send_append_entries(self, peer):
        """Send append entries (heartbeat or log replication)"""
        # Simplified implementation
        pass

# Example usage
peers = [
    {'id': 1, 'region': 'us-east', 'latency': 10},
    {'id': 2, 'region': 'us-east', 'latency': 10},
    {'id': 3, 'region': 'us-west', 'latency': 70},
    {'id': 4, 'region': 'eu-west', 'latency': 90},
    {'id': 5, 'region': 'apac', 'latency': 200},
]

node = RaftNode(node_id=1, region='us-east', peers=peers)
