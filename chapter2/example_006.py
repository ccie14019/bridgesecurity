# From: chapter2
# Language: python

from flask import Flask, jsonify, request
from functools import wraps

app = Flask(__name__)

def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.headers.get('Authorization')
        if not auth or not verify_token(auth):
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated

@app.route('/api/v1/status')
def status():
    """Public status endpoint"""
    return jsonify({
        'status': 'operational',
        'validators': get_validator_count(),
        'uptime': get_uptime()
    })

@app.route('/api/v1/validators')
@require_auth
def validators():
    """Protected validator info"""
    return jsonify({
        'validators': get_validator_details()
    })

@app.route('/api/v1/admin/pause', methods=['POST'])
@require_auth
def pause_bridge():
    """Admin endpoint to pause bridge"""
    if not is_admin(request.headers.get('Authorization')):
        return jsonify({'error': 'Forbidden'}), 403
        
    pause_operations()
    return jsonify({'status': 'paused'})
