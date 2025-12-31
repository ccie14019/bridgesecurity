# From: chapter3
# Language: bash

# Install RPKI validator
apt-get install routinator

# Start routinator
routinator init
routinator server --http 0.0.0.0:8323 &

# Configure FRR to use routinator
vtysh
configure terminal

# Add RPKI cache server
rpki
  rpki cache 127.0.0.1 8323 preference 1
  exit

# Create route-map to handle RPKI validation
route-map RPKI-VALIDATE permit 10
  match rpki valid
  set local-preference 200
route-map RPKI-VALIDATE permit 20
  match rpki notfound
  set local-preference 100
route-map RPKI-VALIDATE deny 30
  match rpki invalid

# Apply to BGP neighbor
router bgp 64500
  neighbor 203.0.113.1 remote-as 64501
  neighbor 203.0.113.1 route-map RPKI-VALIDATE in
