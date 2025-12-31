# From: chapter9
# Language: python

#!/usr/bin/env python3
"""
Monitor blockchain state for bridge security
"""

from web3 import Web3
from prometheus_client import start_http_server, Gauge, Counter
import time
import json

# Metrics
block_height = Gauge('blockchain_block_height', 'Current block height', ['chain'])
validator_balance = Gauge('validator_balance_eth', 'Validator balance in ETH', ['validator'])
bridge_locked_tokens = Gauge('bridge_locked_tokens', 'Tokens locked in bridge', ['token'])
minting_events = Counter('bridge_minting_events_total', 'Minting events', ['token'])
burning_events = Counter('bridge_burning_events_total', 'Burning events', ['token'])
suspicious_events = Counter('bridge_suspicious_events_total', 'Suspicious events', ['type'])

class BlockchainMonitor:
    """Monitor blockchain for bridge security"""
    
    def __init__(self, eth_rpc, solana_rpc):
        self.eth = Web3(Web3.HTTPProvider(eth_rpc))
        # Solana connection would go here
        
        self.bridge_contract_address = '0x...'  # Bridge contract address
        self.bridge_abi = self.load_bridge_abi()
        self.bridge_contract = self.eth.eth.contract(
            address=self.bridge_contract_address,
            abi=self.bridge_abi
        )
        
        self.validators = [
            '0x...',  # Validator 1 address
            '0x...',  # Validator 2 address
            # ... more validators
        ]
        
        self.last_block = 0
    
    def load_bridge_abi(self):
        """Load bridge contract ABI"""
        with open('bridge_abi.json', 'r') as f:
            return json.load(f)
    
    def monitor_block_height(self):
        """Monitor block height"""
        block = self.eth.eth.block_number
        block_height.labels(chain='ethereum').set(block)
        return block
    
    def monitor_validator_balances(self):
        """Monitor validator balances"""
        for i, validator in enumerate(self.validators):
            balance = self.eth.eth.get_balance(validator)
            balance_eth = self.eth.from_wei(balance, 'ether')
            validator_balance.labels(validator=f'validator{i+1}').set(float(balance_eth))
            
            # Alert if balance too low
            if balance_eth < 0.1:
                suspicious_events.labels(type='low_validator_balance').inc()
                print(f"⚠️  Validator {i+1} balance low: {balance_eth} ETH")
    
    def monitor_bridge_state(self):
        """Monitor bridge contract state"""
        # Get locked token amounts
        tokens = ['ETH', 'USDC', 'USDT']
        for token in tokens:
            try:
                locked = self.bridge_contract.functions.getLockedAmount(token).call()
                bridge_locked_tokens.labels(token=token).set(locked)
            except Exception as e:
                print(f"Error getting locked amount for {token}: {e}")
    
    def monitor_events(self, from_block, to_block):
        """Monitor bridge events"""
        # Monitor Mint events
        mint_filter = self.bridge_contract.events.Mint.create_filter(
            fromBlock=from_block,
            toBlock=to_block
        )
        
        for event in mint_filter.get_all_entries():
            amount = event['args']['amount']
            token = event['args']['token']
            recipient = event['args']['recipient']
            
            minting_events.labels(token=token).inc()
            
            # Check for suspicious minting
            if amount > self.eth.to_wei(1000, 'ether'):  # > 1000 tokens
                suspicious_events.labels(type='large_mint').inc()
                print(f"⚠️  Large mint detected: {amount} {token} to {recipient}")
        
        # Monitor Burn events
        burn_filter = self.bridge_contract.events.Burn.create_filter(
            fromBlock=from_block,
            toBlock=to_block
        )
        
        for event in burn_filter.get_all_entries():
            amount = event['args']['amount']
            token = event['args']['token']
            
            burning_events.labels(token=token).inc()
            
            # Check for suspicious burning
            if amount > self.eth.to_wei(1000, 'ether'):
                suspicious_events.labels(type='large_burn').inc()
                print(f"⚠️  Large burn detected: {amount} {token}")
    
    def check_balance_consistency(self):
        """Check if locked tokens match minted tokens"""
        # This would compare locked tokens on source chain
        # with minted tokens on destination chain
        pass
    
    def monitor_loop(self):
        """Main monitoring loop"""
        print("Starting blockchain monitoring...")
        
        while True:
            try:
                # Monitor block height
                current_block = self.monitor_block_height()
                
                # Monitor validator balances
                self.monitor_validator_balances()
                
                # Monitor bridge state
                self.monitor_bridge_state()
                
                # Monitor events since last check
                if self.last_block > 0:
                    self.monitor_events(self.last_block + 1, current_block)
                
                self.last_block = current_block
                
                # Check balance consistency
                self.check_balance_consistency()
                
            except Exception as e:
                print(f"Error in monitoring loop: {e}")
            
            time.sleep(12)  # Check every block (~12 seconds for Ethereum)

# Start monitoring
if __name__ == '__main__':
    start_http_server(9104)
    
    monitor = BlockchainMonitor(
        eth_rpc='https://eth-mainnet.g.alchemy.com/v2/YOUR_KEY',
        solana_rpc='https://api.mainnet-beta.solana.com'
    )
    
    monitor.monitor_loop()
