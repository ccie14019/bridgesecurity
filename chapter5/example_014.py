# From: chapter5
# Language: python

#!/usr/bin/env python3
"""
DHT-based validator discovery
Uses Kademlia DHT for decentralized peer discovery
"""

from kademlia.network import Server
import asyncio
import json

class DHTValidatorDiscovery:
    """Decentralized validator discovery using DHT"""
    
    def __init__(self, bootstrap_nodes, listen_port=8468):
        self.server = Server()
        self.bootstrap_nodes = bootstrap_nodes
        self.listen_port = listen_port
    
    async def start(self):
        """Start DHT node"""
        await self.server.listen(self.listen_port)
        
        # Bootstrap from known nodes
        await self.server.bootstrap(self.bootstrap_nodes)
    
    async def announce_validator(self, validator_info):
        """Announce this validator to the DHT"""
        key = f"validator:{validator_info['public_key']}"
        value = json.dumps({
            'ip': validator_info['ip'],
            'port': validator_info['port'],
            'public_key': validator_info['public_key'],
            'timestamp': validator_info['timestamp']
        })
        
        await self.server.set(key, value)
        print(f"Announced validator: {validator_info['public_key'][:16]}...")
    
    async def discover_validators(self, network_id):
        """Discover validators for a specific network"""
        # Query DHT for validator list
        key = f"network:{network_id}:validators"
        value = await self.server.get(key)
        
        if value is None:
            return []
        
        validator_keys = json.loads(value)
        validators = []
        
        # Fetch each validator's info
        for pub_key in validator_keys:
            key = f"validator:{pub_key}"
            value = await self.server.get(key)
            
            if value:
                validators.append(json.loads(value))
        
        return validators
    
    async def update_validator_list(self, network_id, validator_keys):
        """Update the list of validators for a network"""
        key = f"network:{network_id}:validators"
        value = json.dumps(validator_keys)
        
        await self.server.set(key, value)

# Usage
async def main():
    # Bootstrap nodes (hardcoded or from config)
    bootstrap_nodes = [
        ('bootstrap1.bridge.example.com', 8468),
        ('bootstrap2.bridge.example.com', 8468),
    ]
    
    discovery = DHTValidatorDiscovery(bootstrap_nodes)
    await discovery.start()
    
    # Announce this validator
    await discovery.announce_validator({
        'ip': '203.0.113.10',
        'port': 9000,
        'public_key': '0x1234...',
        'timestamp': int(time.time())
    })
    
    # Discover other validators
    validators = await discovery.discover_validators('ethereum-solana-bridge')
    
    for v in validators:
        print(f"Found validator: {v['public_key'][:16]}... at {v['ip']}:{v['port']}")

asyncio.run(main())
