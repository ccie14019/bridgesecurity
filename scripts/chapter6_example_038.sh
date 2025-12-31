# From: chapter6
# Language: bash

# Check WireGuard status
wg show

# Ping other validators
ping 10.100.0.2
ping 10.100.0.3
ping 10.100.0.4

# Check latency
for i in {2..10}; do
    echo "Validator $i:"
    ping -c 3 10.100.0.$i | grep avg
done
