# From: chapter7
# Language: python

#!/usr/bin/env python3
"""
Multi-region health monitoring and failover
"""

import time
import requests
from datetime import datetime, timedelta
from enum import Enum

class RegionStatus(Enum):
    HEALTHY = 1
    DEGRADED = 2
    FAILED = 3

class HealthMonitor:
    """Monitor health of all regions"""
    
    def __init__(self, regions):
        self.regions = regions
        self.health_history = {r['name']: [] for r in regions}
        self.current_primary = None
    
    def check_region_health(self, region):
        """Check health of a region"""
        checks = {
            'validators': self._check_validators(region),
            'database': self._check_database(region),
            'network': self._check_network(region),
            'consensus': self._check_consensus(region),
        }
        
        # Calculate health score
        healthy_checks = sum(1 for v in checks.values() if v)
        health_score = healthy_checks / len(checks)
        
        # Determine status
        if health_score >= 0.9:
            status = RegionStatus.HEALTHY
        elif health_score >= 0.5:
            status = RegionStatus.DEGRADED
        else:
            status = RegionStatus.FAILED
        
        # Record in history
        self.health_history[region['name']].append({
            'timestamp': datetime.now(),
            'status': status,
            'score': health_score,
            'checks': checks
        })
        
        # Keep only last 100 checks
        self.health_history[region['name']] = \
            self.health_history[region['name']][-100:]
        
        return status, health_score, checks
    
    def _check_validators(self, region):
        """Check if validators are responding"""
        try:
            response = requests.get(
                f"{region['endpoint']}/health",
                timeout=5
            )
            return response.status_code == 200
        except Exception:
            return False
    
    def _check_database(self, region):
        """Check database connectivity"""
        try:
            response = requests.get(
                f"{region['endpoint']}/db/health",
                timeout=5
            )
            return response.status_code == 200
        except Exception:
            return False
    
    def _check_network(self, region):
        """Check network connectivity"""
        try:
            # Check latency to other regions
            for other_region in self.regions:
                if other_region['name'] == region['name']:
                    continue
                
                start = time.time()
                requests.get(
                    f"{other_region['endpoint']}/ping",
                    timeout=2
                )
                latency = (time.time() - start) * 1000
                
                # Fail if latency too high
                if latency > 500:
                    return False
            
            return True
        except Exception:
            return False
    
    def _check_consensus(self, region):
        """Check consensus participation"""
        try:
            response = requests.get(
                f"{region['endpoint']}/consensus/status",
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                # Check if participating in consensus
                return data.get('participating', False)
            
            return False
        except Exception:
            return False
    
    def should_failover(self, region):
        """Determine if failover is needed"""
        # Get recent health history
        recent = self.health_history[region['name']][-10:]
        
        if len(recent) < 10:
            return False
        
        # Count failures
        failures = sum(1 for h in recent if h['status'] == RegionStatus.FAILED)
        
        # Failover if 7 out of last 10 checks failed
        return failures >= 7
    
    def select_failover_target(self):
        """Select best region for failover"""
        candidates = []
        
        for region in self.regions:
            if region['name'] == self.current_primary:
                continue
            
            recent = self.health_history[region['name']][-10:]
            if not recent:
                continue
            
            # Calculate average health score
            avg_score = sum(h['score'] for h in recent) / len(recent)
            
            if avg_score >= 0.8:
                candidates.append({
                    'region': region,
                    'score': avg_score
                })
        
        if not candidates:
            return None
        
        # Select region with highest score
        best = max(candidates, key=lambda x: x['score'])
        return best['region']
    
    def monitor_loop(self):
        """Main monitoring loop"""
        print("Starting health monitoring...")
        
        while True:
            for region in self.regions:
                status, score, checks = self.check_region_health(region)
                
                print(f"[{datetime.now()}] {region['name']}:")
                print(f"  Status: {status.name}")
                print(f"  Score: {score:.2f}")
                print(f"  Checks: {checks}")
                
                # Check if failover needed
                if region['name'] == self.current_primary:
                    if self.should_failover(region):
                        print(f"⚠️  FAILOVER NEEDED for {region['name']}")
                        self.initiate_failover()
            
            time.sleep(30)
    
    def initiate_failover(self):
        """Initiate failover to backup region"""
        print(f"Initiating failover from {self.current_primary}...")
        
        # Select failover target
        target = self.select_failover_target()
        
        if not target:
            print("❌ No healthy failover target available!")
            return False
        
        print(f"Failing over to {target['name']}...")
        
        # Execute failover
        success = self.execute_failover(target)
        
        if success:
            self.current_primary = target['name']
            print(f"✓ Failover complete. New primary: {target['name']}")
        else:
            print(f"❌ Failover failed!")
        
        return success
    
    def execute_failover(self, target_region):
        """Execute failover to target region"""
        try:
            # 1. Update DNS to point to new region
            self._update_dns(target_region)
            
            # 2. Promote standby database to primary
            self._promote_database(target_region)
            
            # 3. Activate standby validators
            self._activate_validators(target_region)
            
            # 4. Update load balancer
            self._update_load_balancer(target_region)
            
            # 5. Verify failover
            time.sleep(10)
            status, score, _ = self.check_region_health(target_region)
            
            return status == RegionStatus.HEALTHY
            
        except Exception as e:
            print(f"Failover error: {e}")
            return False
    
    def _update_dns(self, region):
        """Update DNS to point to new region"""
        # Implementation depends on DNS provider
        pass
    
    def _promote_database(self, region):
        """Promote standby database to primary"""
        # Implementation depends on database
        pass
    
    def _activate_validators(self, region):
        """Activate standby validators"""
        # Implementation depends on validator software
        pass
    
    def _update_load_balancer(self, region):
        """Update load balancer configuration"""
        # Implementation depends on load balancer
        pass

# Usage
regions = [
    {
        'name': 'us-east',
        'endpoint': 'https://us-east.bridge.example.com',
        'priority': 1
    },
    {
        'name': 'eu-west',
        'endpoint': 'https://eu-west.bridge.example.com',
        'priority': 2
    },
    {
        'name': 'apac-southeast',
        'endpoint': 'https://apac.bridge.example.com',
        'priority': 3
    }
]

monitor = HealthMonitor(regions)
monitor.current_primary = 'us-east'
monitor.monitor_loop()
