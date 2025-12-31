# From: chapter8
# Language: python

#!/usr/bin/env python3
"""
Automated certificate rotation for validators
"""

import subprocess
import os
import time
from datetime import datetime, timedelta
import shutil

class CertificateRotator:
    """Automate certificate rotation"""
    
    def __init__(self, ca_dir="/etc/bridge-ca"):
        self.ca_dir = ca_dir
        self.rotation_threshold_days = 30  # Rotate when < 30 days remaining
    
    def check_certificate_expiry(self, cert_path):
        """Check when certificate expires"""
        result = subprocess.run(
            ['openssl', 'x509', '-enddate', '-noout', '-in', cert_path],
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            return None
        
        # Parse expiry date
        expiry_str = result.stdout.strip().replace('notAfter=', '')
        expiry_date = datetime.strptime(expiry_str, '%b %d %H:%M:%S %Y %Z')
        
        return expiry_date
    
    def needs_rotation(self, cert_path):
        """Check if certificate needs rotation"""
        expiry_date = self.check_certificate_expiry(cert_path)
        
        if not expiry_date:
            return True
        
        days_until_expiry = (expiry_date - datetime.now()).days
        
        return days_until_expiry < self.rotation_threshold_days
    
    def rotate_validator_certificate(self, validator_id):
        """Rotate certificate for a validator"""
        print(f"Rotating certificate for validator{validator_id}...")
        
        cert_path = f"{self.ca_dir}/certs/validator{validator_id}.crt"
        key_path = f"{self.ca_dir}/private/validator{validator_id}.key"
        
        # Backup old certificate
        backup_dir = f"{self.ca_dir}/backup/{datetime.now().strftime('%Y%m%d')}"
        os.makedirs(backup_dir, exist_ok=True)
        
        if os.path.exists(cert_path):
            shutil.copy(cert_path, f"{backup_dir}/validator{validator_id}.crt")
        if os.path.exists(key_path):
            shutil.copy(key_path, f"{backup_dir}/validator{validator_id}.key")
        
        # Generate new key
        subprocess.run([
            'openssl', 'genrsa',
            '-out', key_path,
            '2048'
        ], check=True)
        
        os.chmod(key_path, 0o400)
        
        # Generate CSR
        csr_path = f"{self.ca_dir}/csr/validator{validator_id}.csr"
        subprocess.run([
            'openssl', 'req', '-new',
            '-key', key_path,
            '-out', csr_path,
            '-subj', f'/C=US/ST=State/L=City/O=Bridge/OU=Validators/CN=validator{validator_id}.bridge.example.com'
        ], check=True)
        
        # Sign with CA
        subprocess.run([
            'openssl', 'ca',
            '-config', f"{self.ca_dir}/ca.conf",
            '-extensions', 'v3_validator',
            '-days', '365',
            '-notext', '-md', 'sha256',
            '-in', csr_path,
            '-out', cert_path,
            '-batch'
        ], check=True)
        
        print(f"Certificate rotated for validator{validator_id}")
        
        return cert_path, key_path
    
    def deploy_certificate(self, validator_id, cert_path, key_path):
        """Deploy new certificate to validator"""
        # Copy to validator
        validator_host = f"validator{validator_id}.bridge.example.com"
        
        subprocess.run([
            'scp', cert_path,
            f"{validator_host}:/etc/bridge/certs/validator.crt"
        ], check=True)
        
        subprocess.run([
            'scp', key_path,
            f"{validator_host}:/etc/bridge/certs/validator.key"
        ], check=True)
        
        # Restart validator service
        subprocess.run([
            'ssh', validator_host,
            'systemctl', 'restart', 'validator'
        ], check=True)
        
        print(f"Certificate deployed to validator{validator_id}")
    
    def rotate_all_validators(self, validator_count=10):
        """Rotate certificates for all validators"""
        for i in range(1, validator_count + 1):
            cert_path = f"{self.ca_dir}/certs/validator{i}.crt"
            
            if not os.path.exists(cert_path):
                print(f"Certificate not found for validator{i}, generating...")
                cert_path, key_path = self.rotate_validator_certificate(i)
                self.deploy_certificate(i, cert_path, key_path)
                continue
            
            if self.needs_rotation(cert_path):
                print(f"Certificate for validator{i} needs rotation")
                cert_path, key_path = self.rotate_validator_certificate(i)
                self.deploy_certificate(i, cert_path, key_path)
            else:
                expiry = self.check_certificate_expiry(cert_path)
                days = (expiry - datetime.now()).days
                print(f"Certificate for validator{i} valid for {days} more days")
    
    def run_rotation_loop(self):
        """Run continuous rotation loop"""
        print("Starting certificate rotation service...")
        
        while True:
            print(f"\n=== Certificate Rotation Check: {datetime.now()} ===\n")
            
            try:
                self.rotate_all_validators()
            except Exception as e:
                print(f"Error during rotation: {e}")
            
            print("\nNext check in 24 hours...\n")
            time.sleep(86400)  # Check daily

# Usage
if __name__ == '__main__':
    rotator = CertificateRotator()
    rotator.run_rotation_loop()
