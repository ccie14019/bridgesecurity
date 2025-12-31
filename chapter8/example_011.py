# From: chapter8
# Language: python

#!/usr/bin/env python3
"""
Validator with mTLS authentication
"""

import ssl
import socket
import requests
from http.server import HTTPServer, BaseHTTPRequestHandler

class ValidatorServer:
    """Validator server with mTLS"""
    
    def __init__(self, validator_id, port=9000):
        self.validator_id = validator_id
        self.port = port
        self.cert_dir = "/etc/bridge-ca"
    
    def create_ssl_context(self):
        """Create SSL context for mTLS"""
        context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
        
        # Load server certificate and key
        context.load_cert_chain(
            certfile=f"{self.cert_dir}/certs/validator{self.validator_id}.crt",
            keyfile=f"{self.cert_dir}/private/validator{self.validator_id}.key"
        )
        
        # Load CA certificate for client verification
        context.load_verify_locations(
            cafile=f"{self.cert_dir}/certs/ca.crt"
        )
        
        # Require client certificate
        context.verify_mode = ssl.CERT_REQUIRED
        
        # Use strong protocols and ciphers
        context.minimum_version = ssl.TLSVersion.TLSv1_2
        context.set_ciphers('ECDHE+AESGCM:ECDHE+CHACHA20:DHE+AESGCM:DHE+CHACHA20:!aNULL:!MD5:!DSS')
        
        return context
    
    def start(self):
        """Start validator server"""
        handler = self.create_handler()
        server = HTTPServer(('0.0.0.0', self.port), handler)
        
        # Wrap with SSL
        context = self.create_ssl_context()
        server.socket = context.wrap_socket(server.socket, server_side=True)
        
        print(f"Validator {self.validator_id} listening on port {self.port} with mTLS")
        server.serve_forever()
    
    def create_handler(self):
        """Create request handler"""
        validator_id = self.validator_id
        
        class ValidatorHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                # Get client certificate
                client_cert = self.request.getpeercert()
                
                if not client_cert:
                    self.send_response(401)
                    self.end_headers()
                    return
                
                # Extract client identity
                subject = dict(x[0] for x in client_cert['subject'])
                client_cn = subject.get('commonName')
                
                print(f"Request from: {client_cn}")
                
                # Verify client is a validator
                if not client_cn or not client_cn.startswith('validator'):
                    self.send_response(403)
                    self.end_headers()
                    return
                
                # Process request
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(f'{{"validator": "{validator_id}", "status": "ok"}}'.encode())
        
        return ValidatorHandler

class ValidatorClient:
    """Validator client with mTLS"""
    
    def __init__(self, validator_id):
        self.validator_id = validator_id
        self.cert_dir = "/etc/bridge-ca"
        self.session = self.create_session()
    
    def create_session(self):
        """Create requests session with mTLS"""
        session = requests.Session()
        
        # Set client certificate
        session.cert = (
            f"{self.cert_dir}/certs/validator{self.validator_id}.crt",
            f"{self.cert_dir}/private/validator{self.validator_id}.key"
        )
        
        # Set CA certificate for server verification
        session.verify = f"{self.cert_dir}/certs/ca.crt"
        
        return session
    
    def call_validator(self, target_validator, endpoint="/status"):
        """Call another validator"""
        url = f"https://validator{target_validator}.bridge.example.com:9000{endpoint}"
        
        try:
            response = self.session.get(url, timeout=5)
            return response.json()
        except Exception as e:
            print(f"Error calling validator{target_validator}: {e}")
            return None

# Usage
if __name__ == '__main__':
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python validator.py <validator_id>")
        sys.exit(1)
    
    validator_id = sys.argv[1]
    
    # Start server
    server = ValidatorServer(validator_id)
    server.start()
