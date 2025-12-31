# From: chapter3
# Language: bash

docker exec as64500-router vtysh -c "show bgp ipv4 unicast 10.0.1.0/24 json" | jq '.paths[].rpki'
