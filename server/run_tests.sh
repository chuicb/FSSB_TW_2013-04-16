#!/bin/sh
# Run every server test. The third one needs unicorn + the game exe.
set -e
cd "$(dirname "$0")/.."
echo "=== protocol (no socket) ==="
python3 server/tests/test_protocol.py
echo
echo "=== socket ==="
python3 server/tests/test_socket.py
echo
if python3 -c 'import unicorn' 2>/dev/null; then
    echo "=== vs real client (unicorn) ==="
    python3 server/tests/test_vs_real_client.py
else
    echo "=== vs real client: SKIPPED (pip install unicorn pefile) ==="
fi
