# From: chapter3
# Language: bash

# Create test ROA
docker exec routinator sh -c "echo '10.0.1.0/24 => 64500' > /root/.rpki-cache/test.roa"
