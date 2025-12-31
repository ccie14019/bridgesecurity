# From: chapter6
# Language: bash

kubectl apply -f validator-network-policy.yaml

# Verify policy
kubectl get networkpolicy -n validators
kubectl describe networkpolicy validator-network-policy -n validators
