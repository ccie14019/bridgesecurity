# From: chapter6
# Language: python

#!/usr/bin/env python3
"""
Validator with mTLS authentication
"""

import ssl
import socket
from http.server import HTTPServer, BaseHTTPRequestHandler

class ValidatorHandler(BaseHTTPRequestHandler):
    """Handle validator API requests"""
    
    def do_GET(self):
        # Get client certificate
        client_cert = self.request.getpeercert()
        
        if not client_cert:
            self.send_response(401)
            self.end_headers()
            return
        
        # Verify client identity
        subject = dict(x[0] for x in client_cert['subject'])
        cn = subject.get('commonName')
        
        if not cn or not cn.startswith('validator'):
            self.send_response(403)
            self.end_headers()
            return
        
        # Process request
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(b'{"status": "ok"}')

def run_server():
    """Run validator server with mTLS"""
    
    # Create SSL context
    context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
    context.load_cert_chain(
        certfile='/etc/validator/validator1.crt',
        keyfile='/etc/validator/validator1.key'
    )
    context.load_verify_locations(cafile='/etc/validator/ca.crt')
    context.verify_mode = ssl.CERT_REQUIRED
    
    # Create server
    server = HTTPServer(('0.0.0.0', 9000), ValidatorHandler)
    server.socket = context.wrap_socket(server.socket, server_side=True)
    
    print("Validator server running with mTLS on port 9000")
    server.serve_forever()

if __name__ == '__main__':
    run_server()
