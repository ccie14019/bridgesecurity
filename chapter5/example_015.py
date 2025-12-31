# From: chapter5
# Language: python

#!/usr/bin/env python3
"""
Hybrid validator discovery
Tries multiple methods in order of preference
"""

class HybridValidatorDiscovery:
    """Multi-method validator discovery with fallback"""
    
    def __init__(self, config):
        self.config = config
        self.static_validators = config.get('static_validators', [])
        self.dns_domain = config.get('dns_domain')
        self.dht_bootstrap = config.get('dht_bootstrap', [])
    
    async def discover(self):
        """Discover validators using multiple methods"""
        validators = []
        
        # Method 1: Static configuration (highest priority)
        if self.static_validators:
            print("Using static validator configuration")
            validators.extend(self.static_validators)
        
        # Method 2: DNS with DNSSEC (if static list is incomplete)
        if len(validators) < 3 and self.dns_domain:
            print("Discovering validators via DNS...")
            try:
                dns_discovery = ValidatorDiscovery(self.dns_domain)
                dns_validators = dns_discovery.discover_with_validation()
                
                # Only add validators with valid DNSSEC
                for v in dns_validators:
                    if v.get('dnssec_valid', False):
                        validators.append(v)
                    else:
                        print(f"Skipping {v['hostname']} (DNSSEC validation failed)")
            except Exception as e:
                print(f"DNS discovery failed: {e}")
        
        # Method 3: DHT (if still need more validators)
        if len(validators) < 3 and self.dht_bootstrap:
            print("Discovering validators via DHT...")
            try:
                dht_discovery = DHTValidatorDiscovery(self.dht_bootstrap)
                await dht_discovery.start()
                dht_validators = await dht_discovery.discover_validators(
                    self.config['network_id']
                )
                validators.extend(dht_validators)
            except Exception as e:
                print(f"DHT discovery failed: {e}")
        
        # Deduplicate by public key
        seen = set()
        unique_validators = []
        for v in validators:
            key = v.get('public_key')
            if key and key not in seen:
                seen.add(key)
                unique_validators.append(v)
        
        print(f"Discovered {len(unique_validators)} unique validators")
        return unique_validators
    
    def verify_validator(self, validator):
        """Verify validator identity via challenge-response"""
        # Connect to validator
        # Send challenge (random nonce)
        # Verify signature with public key
        # (Implementation depends on your protocol)
        pass

# Usage
config = {
    'static_validators': [
        {'ip': '203.0.113.10', 'port': 9000, 'public_key': '0x1234...'},
    ],
    'dns_domain': 'bridge.example.com',
    'dht_bootstrap': [
        ('bootstrap1.bridge.example.com', 8468),
        ('bootstrap2.bridge.example.com', 8468),
    ],
    'network_id': 'ethereum-solana-bridge'
}

discovery = HybridValidatorDiscovery(config)
validators = await discovery.discover()
