# From: chapter3
# Language: python

# Simplified route table
routes = [
    {'prefix': '192.0.2.0/24', 'next_hop': 'legitimate_AS', 'path_length': 3},
    {'prefix': '192.0.2.0/25', 'next_hop': 'attacker_AS', 'path_length': 5},
]

def route_packet(destination_ip):
    """Find best matching route for destination IP"""
    best_match = None
    best_prefix_len = 0
    
    for route in routes:
        if ip_matches_prefix(destination_ip, route['prefix']):
            prefix_len = int(route['prefix'].split('/')[1])
            if prefix_len > best_prefix_len:
                best_match = route
                best_prefix_len = prefix_len
    
    return best_match

# Packet destined for 192.0.2.1
result = route_packet('192.0.2.1')
# Returns the /25 route (attacker) even though it has longer AS path
# because /25 is more specific than /24
