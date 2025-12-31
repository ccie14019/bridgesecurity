# From: chapter3
# Language: python

class HijackResponse:
    def __init__(self, bgp_router, upstream_contacts):
        self.bgp_router = bgp_router
        self.upstream_contacts = upstream_contacts
        
    def respond_to_hijack(self, prefix, hijacking_as):
        """Automated response to detected hijack"""
        
        # 1. Announce more specific prefixes
        self.defensive_deaggregation(prefix)
        
        # 2. Contact upstream providers
        self.notify_upstreams(prefix, hijacking_as)
        
        # 3. Activate DDoS protection
        self.activate_ddos_protection()
        
        # 4. Alert operations team
        self.alert_ops_team(prefix, hijacking_as)
        
    def defensive_deaggregation(self, prefix):
        """Announce more specific prefixes"""
        # Split /24 into two /25s
        if prefix.endswith('/24'):
            base = prefix.split('/')[0]
            octets = base.split('.')
            
            # First /25
            prefix1 = f"{base}/25"
            self.bgp_router.announce(prefix1)
            
            # Second /25
            octets[3] = str(int(octets[3]) + 128)
            prefix2 = f"{'.'.join(octets)}/25"
            self.bgp_router.announce(prefix2)
            
    def notify_upstreams(self, prefix, hijacking_as):
        """Notify upstream providers of hijack"""
        for contact in self.upstream_contacts:
            message = f"""
            URGENT: BGP Hijack Detected
            
            Prefix: {prefix}
            Hijacking AS: {hijacking_as}
            Time: {time.time()}
            
            Please filter announcements of {prefix} from AS {hijacking_as}.
            """
            send_email(contact, "BGP Hijack Alert", message)
            
    def activate_ddos_protection(self):
        """Activate DDoS protection services"""
        # Cloudflare API call to enable "Under Attack" mode
        requests.post(
            f'https://api.cloudflare.com/client/v4/zones/{ZONE_ID}/settings/security_level',
            headers={'Authorization': f'Bearer {CF_TOKEN}'},
            json={'value': 'under_attack'}
        )
