# From: chapter5
# Language: bash

# Extract DS records
dnssec-dsfromkey K${DOMAIN}*.key

# Output will look like:
# bridge.example.com. IN DS 12345 13 2 ABC123...
