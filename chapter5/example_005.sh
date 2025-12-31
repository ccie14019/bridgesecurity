# From: chapter5
# Language: bash

0 2 * * * /usr/local/bin/dnssec-resign.sh >> /var/log/dnssec-resign.log 2>&1
