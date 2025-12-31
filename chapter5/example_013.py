# From: chapter5
# Language: python

#!/usr/bin/env python3
"""
DNS-based validator discovery with DNSSEC validation
"""

import dns.resolver
import dns.dnssec
import dns.message
import dns.query
import dns.rdatatype

class ValidatorDiscovery:
    """Discover validators via DNS with DNSSEC validation"""
    
    def __init__(self, domain, nameserver='1.1.1.1'):
        self.domain = domain
        self.nameserver = nameserver
        self.resolver = dns.resolver.Resolver()
        self.resolver.nameservers = [nameserver]
    
    def discover_validators(self):
        """Discover validators via SRV records"""
        srv_query = f"_validator._tcp.{self.domain}"
        
        try:
            # Query SRV records
            answers = self.resolver.resolve(srv_query, 'SRV')
            
            validators = []
            for rdata in answers:
                validator = {
                    'hostname': str(rdata.target).rstrip('.'),
                    'port': rdata.port,
                    'priority': rdata.priority,
                    'weight': rdata.weight
                }
                
                # Resolve A record
                try:
                    a_answers = self.resolver.resolve(validator['hostname'], 'A')
                    validator['ip'] = str(a_answers[0])
                except Exception as e:
                    print(f"Failed to resolve {validator['hostname']}: {e}")
                    continue
                
                # Get public key from TXT record
                try:
                    txt_answers = self.resolver.resolve(validator['hostname'], 'TXT')
                    for txt in txt_answers:
                        txt_str = str(txt).strip('"')
                        if txt_str.startswith('pubkey='):
                            validator['public_key'] = txt_str.split('=')[1]
                except Exception as e:
                    print(f"Failed to get public key for {validator['hostname']}: {e}")
                
                validators.append(validator)
            
            return validators
            
        except Exception as e:
            print(f"Failed to discover validators: {e}")
            return []
    
    def validate_dnssec(self, name, rdtype):
        """Validate DNSSEC signatures for a query"""
        try:
            # Query with DNSSEC
            request = dns.message.make_query(name, rdtype, want_dnssec=True)
            response = dns.query.udp(request, self.nameserver)
            
            # Check if response is authenticated
            if response.flags & dns.flags.AD:
                return True, "DNSSEC validated"
            else:
                return False, "DNSSEC validation failed"
                
        except Exception as e:
            return False, f"DNSSEC validation error: {e}"
    
    def discover_with_validation(self):
        """Discover validators with DNSSEC validation"""
        srv_query = f"_validator._tcp.{self.domain}"
        
        # Validate DNSSEC for SRV query
        valid, message = self.validate_dnssec(srv_query, dns.rdatatype.SRV)
        if not valid:
            print(f"WARNING: {message}")
            print("Proceeding without DNSSEC validation (INSECURE)")
        
        validators = self.discover_validators()
        
        # Validate DNSSEC for each validator's A record
        for validator in validators:
            valid, message = self.validate_dnssec(
                validator['hostname'],
                dns.rdatatype.A
            )
            validator['dnssec_valid'] = valid
            
            if not valid:
                print(f"WARNING: DNSSEC validation failed for {validator['hostname']}")
        
        return validators

# Usage
discovery = ValidatorDiscovery('bridge.example.com')
validators = discovery.discover_with_validation()

for v in validators:
    print(f"Validator: {v['hostname']}")
    print(f"  IP: {v['ip']}:{v['port']}")
    print(f"  Public Key: {v.get('public_key', 'N/A')}")
    print(f"  DNSSEC Valid: {v.get('dnssec_valid', False)}")
    print()
