# From: chapter6
# Language: python

#!/usr/bin/env python3
"""
Just-In-Time access system for validator management
"""

import time
import hmac
import hashlib
import json
from datetime import datetime, timedelta

class JITAccessManager:
    """Manage just-in-time access to validators"""
    
    def __init__(self, secret_key):
        self.secret_key = secret_key
        self.active_sessions = {}
    
    def request_access(self, user, validator, reason, duration_minutes=30):
        """Request temporary access to a validator"""
        
        # Generate session token
        session_id = self._generate_token(user, validator)
        
        # Set expiration
        expires_at = datetime.now() + timedelta(minutes=duration_minutes)
        
        # Store session
        self.active_sessions[session_id] = {
            'user': user,
            'validator': validator,
            'reason': reason,
            'granted_at': datetime.now(),
            'expires_at': expires_at
        }
        
        # Log access request
        print(f"Access granted:")
        print(f"  User: {user}")
        print(f"  Validator: {validator}")
        print(f"  Reason: {reason}")
        print(f"  Expires: {expires_at}")
        print(f"  Token: {session_id}")
        
        return session_id
    
    def verify_access(self, session_id):
        """Verify if access token is valid"""
        
        if session_id not in self.active_sessions:
            return False, "Invalid session"
        
        session = self.active_sessions[session_id]
        
        if datetime.now() > session['expires_at']:
            del self.active_sessions[session_id]
            return False, "Session expired"
        
        return True, session
    
    def revoke_access(self, session_id):
        """Revoke access immediately"""
        
        if session_id in self.active_sessions:
            session = self.active_sessions[session_id]
            del self.active_sessions[session_id]
            
            print(f"Access revoked:")
            print(f"  User: {session['user']}")
            print(f"  Validator: {session['validator']}")
            
            return True
        
        return False
    
    def _generate_token(self, user, validator):
        """Generate secure session token"""
        
        data = f"{user}:{validator}:{time.time()}"
        signature = hmac.new(
            self.secret_key.encode(),
            data.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return f"{data}:{signature}"

# Usage
manager = JITAccessManager(secret_key="your-secret-key")

# Request access
token = manager.request_access(
    user="admin@example.com",
    validator="validator1",
    reason="Emergency maintenance",
    duration_minutes=30
)

# Verify access
valid, session = manager.verify_access(token)
if valid:
    print(f"Access verified for {session['user']}")
else:
    print(f"Access denied: {session}")

# Revoke access
manager.revoke_access(token)
