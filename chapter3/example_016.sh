# From: chapter3
# Language: bash

docker exec as64502-router vtysh
configure terminal
router bgp 64502
 network 10.0.1.0/24
 exit
exit
write memory
