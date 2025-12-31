# From: chapter5
# Language: bash

# Test DNSSEC validation
dig +dnssec bridge.example.com

# Should see RRSIG records in response
# and 'ad' (authenticated data) flag set

# Verify chain of trust
delv @localhost bridge.example.com

# Should show "fully validated"
