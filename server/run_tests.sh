#!/bin/sh
# Run every server test. The unicorn ones need the game exe + unicorn + pefile.
set -e
cd "$(dirname "$0")/.."
echo "=== protocol (no socket) ==="
python3 server/tests/test_protocol.py
echo
echo "=== socket ==="
python3 server/tests/test_socket.py
echo
echo "=== lobby handlers ==="
python3 server/tests/test_lobby.py
echo
echo "=== codec / schemas ==="
python3 server/tests/test_codec.py
echo
echo "=== login session (3005) ==="
python3 server/tests/test_login.py
echo
if python3 -c 'import unicorn' 2>/dev/null; then
    echo "=== vs real client (unicorn) ==="
    python3 server/tests/test_vs_real_client.py
    echo
    echo "=== player info 1101 vs real composer ==="
    python3 server/tests/test_player_info.py
    echo
    echo "=== login 3005 vs real machine code ==="
    python3 server/tests/test_login_flow.py
    echo
    echo "=== 6077 field mapping vs real machine code ==="
    python3 analysis/verify_6077.py
    echo
    echo "=== 6011 field mapping vs real machine code ==="
    python3 analysis/verify_6011.py
    echo
    echo "=== 3002 channel selectors vs real machine code ==="
    python3 analysis/verify_3002.py
    echo
    echo "=== 4010 in-room player list vs real machine code ==="
    python3 analysis/verify_4010.py
    echo
    echo "=== room-layer dispatch table ==="
    python3 server/tests/test_room_ids.py
    echo
    echo "=== tournament layer vs real machine code ==="
    python3 analysis/verify_tournament.py
    echo
    echo "=== 3450 acknowledgement vs real machine code ==="
    python3 analysis/verify_3450.py
    echo
    echo "=== packet direction ==="
    python3 analysis/verify_direction.py
    echo
    echo "=== 600/600 packets through the real coder ==="
    python3 analysis/verify_coder.py
    echo
    echo "=== 3002 kind-1/2 room fields vs real machine code ==="
    python3 analysis/verify_3002_rooms.py
    echo
    echo "=== 4002/8008 leave-room mode fork vs real machine code ==="
    python3 analysis/verify_4002.py
    echo
    echo "=== 8280/8408 payloadless room exits ==="
    python3 analysis/verify_room_exit.py
    echo
    echo "=== lobby 96 / room 107: tables + inline arms ==="
    python3 analysis/verify_table_sizes.py
    echo
    echo "=== vtable arms 6420-6423 resolve to UI operations ==="
    python3 analysis/verify_vtable_arms.py
    echo
    echo "=== base-layer arms: payload bytes read ==="
    python3 analysis/verify_base_arms.py
    echo
    echo "=== 3002 channel payload: 16 vs 12 bytes ==="
    python3 analysis/verify_3002_len.py
    echo
    echo "=== TypeScript id table == the oracle ==="
    python3 analysis/verify_ts_ids.py
    echo
    echo "=== InitializeInstance constants vs the model ==="
    python3 analysis/verify_init_constants.py
    echo
    echo "=== send API layout and call-site census ==="
    python3 analysis/verify_send_api.py
    echo
    echo "=== hex and decimal case labels both extracted ==="
    python3 analysis/extract_cases.py --check
    echo
    echo "=== receive path is vfn[43] ==="
    python3 analysis/verify_slot43.py
    echo
    echo "=== case labels vs arms ==="
    python3 analysis/extract_arms.py
    echo
    echo "=== sub_5ECE70 layer one: 61 ids, not 38 and not 606 ==="
    python3 analysis/verify_base_common.py
    echo
    echo "=== composer senders, branches and writer widths ==="
    python3 analysis/verify_composer_branches.py
    echo
    echo "=== which send sites the client can actually reach ==="
    python3 analysis/reachability.py
    echo
    echo "=== the two big dispatch tables ==="
    python3 analysis/analyse_big_tables.py
    echo
    echo "=== jump tables found by scanning, not by hand ==="
    python3 analysis/scan_jump_tables.py
    echo
    echo "=== dispatch ids, derived three independent ways ==="
    python3 analysis/verify_three_ways.py
    echo
    echo "=== cross-file consistency ==="
    python3 analysis/consistency_audit.py
else
    echo "=== vs real client: SKIPPED (pip install unicorn pefile) ==="
fi
