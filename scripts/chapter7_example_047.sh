# From: chapter7
# Language: bash

#!/bin/bash
# Measure latency between all validator regions

REGIONS=(
    "us-east-1:validator1.us-east.bridge.example.com"
    "us-west-2:validator2.us-west.bridge.example.com"
    "eu-west-1:validator3.eu-west.bridge.example.com"
    "eu-central-1:validator4.eu-central.bridge.example.com"
    "ap-southeast-1:validator5.apac-se.bridge.example.com"
    "ap-northeast-1:validator6.apac-ne.bridge.example.com"
)

echo "Inter-Region Latency Matrix"
echo "============================"
echo

for source in "${REGIONS[@]}"; do
    source_region="${source%%:*}"
    source_host="${source##*:}"
    
    echo "From $source_region:"
    
    for dest in "${REGIONS[@]}"; do
        dest_region="${dest%%:*}"
        dest_host="${dest##*:}"
        
        if [ "$source_region" = "$dest_region" ]; then
            continue
        fi
        
        # Measure latency
        latency=$(ping -c 10 -q "$dest_host" 2>/dev/null | grep avg | awk -F'/' '{print $5}')
        
        if [ -n "$latency" ]; then
            echo "  → $dest_region: ${latency}ms"
        else
            echo "  → $dest_region: UNREACHABLE"
        fi
    done
    
    echo
done
