# From: chapter6
# Language: python

#!/usr/bin/env python3
"""
Generate WireGuard mesh configuration for all validators
"""

import subprocess
import json

class WireGuardMesh:
    """Generate WireGuard mesh network configuration"""
    
    def __init__(self, validators):
        self.validators = validators
        self.base_ip = "10.100.0"
        self.listen_port = 51820
    
    def generate_keypair(self):
        """Generate WireGuard keypair"""
        # Generate private key
        private = subprocess.run(
            ['wg', 'genkey'],
            capture_output=True,
            text=True
        ).stdout.strip()
        
        # Generate public key
        public = subprocess.run(
            ['wg', 'pubkey'],
            input=private,
            capture_output=True,
            text=True
        ).stdout.strip()
        
        return private, public
    
    def generate_config(self, validator_id):
        """Generate WireGuard config for a specific validator"""
        validator = self.validators[validator_id]
        
        config = f"""[Interface]
PrivateKey = {validator['private_key']}
Address = {self.base_ip}.{validator_id}/24
ListenPort = {self.listen_port}

"""
        
        # Add peers (all other validators)
        for peer_id, peer in self.validators.items():
            if peer_id == validator_id:
                continue
            
            config += f"""[Peer]
PublicKey = {peer['public_key']}
AllowedIPs = {self.base_ip}.{peer_id}/32
Endpoint = {peer['endpoint']}:{self.listen_port}
PersistentKeepalive = 25

"""
        
        return config
    
    def generate_all_configs(self):
        """Generate configs for all validators"""
        configs = {}
        
        for validator_id in self.validators.keys():
            config = self.generate_config(validator_id)
            configs[validator_id] = config
        
        return configs
    
    def save_configs(self, output_dir):
        """Save all configs to files"""
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        configs = self.generate_all_configs()
        
        for validator_id, config in configs.items():
            filename = f"{output_dir}/validator{validator_id}-wg0.conf"
            with open(filename, 'w') as f:
                f.write(config)
            
            # Set restrictive permissions
            os.chmod(filename, 0o600)
            
            print(f"Generated: {filename}")

# Define validators
validators = {}

for i in range(1, 11):
    private_key, public_key = WireGuardMesh({}).generate_keypair()
    
    validators[i] = {
        'private_key': private_key,
        'public_key': public_key,
        'endpoint': f'validator{i}.bridge.example.com'
    }

# Generate mesh configuration
mesh = WireGuardMesh(validators)
mesh.save_configs('/tmp/wireguard-configs')

# Save validator info for reference
with open('/tmp/wireguard-configs/validators.json', 'w') as f:
    json.dump(validators, f, indent=2)

print("\nMesh configuration generated successfully!")
print("Deploy configs to validators and start WireGuard:")
print("  scp validator1-wg0.conf validator1:/etc/wireguard/wg0.conf")
print("  ssh validator1 'wg-quick up wg0'")
