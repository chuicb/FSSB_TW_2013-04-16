"""Packet wire codec tests: byte maps, key schedule, tag counters, and round-trips."""

import struct
from collections import defaultdict
from pathlib import Path
from typing import ClassVar
from unittest import TestCase

import packet_wire as pw
from client import source as _source_read


def source() -> list[str]:
    # shared cache: the decompiled source is ~100 MB and every test class used
    # to hold its own copy — process-wide OOM. Load once.
    if not hasattr(source, '_cache'):
        source._cache = _source_read()
    return source._cache


def wire(skey=0x12345678, ckey=0x9ABCDEF0):
    return pw.TCPWire(skey, ckey)


class KeySchedule(TestCase):
    def test_cs_key_and_counters(self):
        w = wire()
        self.assertEqual(w.cs_key, 0x88888888)
        self.assertEqual(w.c_init, 0x444)
        self.assertEqual(w.s_init, 0x888)

    def test_stream_keys(self):
        w = wire()
        self.assertEqual((w.c1, w.c2, w.c3, w.c4), (0x11, 0x1111, 0x11, 0x111114D5))
        self.assertEqual((w.s1, w.s2, w.s3, w.s4), (0xBB, 0xBBBB, 0x77, 0xE891A2B3))

    def test_genkey_rotation(self):
        w = wire(0x12345678, 0)
        mixed = (0x1DA2C7 ^ 0x12345678) & 0xFFFFFFFF
        self.assertEqual(w.key, ((mixed >> 7) | (mixed << 25)) & 0xFFFFFFFF)

    def test_first_tags(self):
        w = wire()
        self.assertEqual((w.c_init + 1) ^ w.cs_key, 0x88888CCD)
        self.assertEqual((w.s_init + 1) ^ w.cs_key, 0x88888001)

    def test_udp_keys_are_fixed(self):
        self.assertEqual(pw.udp_keys(), (0x1A, 0x5541, 0x55, 0x541AA000))


class WireMaps(TestCase):
    def test_c_stream_header_bytes(self):
        pkt = wire().encode_c(1003, b'\x01\x02\x03')
        self.assertEqual(pkt.hex(), 'cdfa888c11881212101312')
        self.assertEqual(pkt[0], 0xCD)          # tag[0]
        self.assertEqual(pkt[3], 0x8C)          # tag[1]
        self.assertEqual(pkt[2], 0x88)          # tag[2]
        self.assertEqual(pkt[5], 0x88)          # tag[3]

    def test_s_stream_header_bytes(self):
        pkt = wire().encode_s(2001, b'\x01\x02\x03')
        self.assertEqual(pkt.hex(), 'bc88b801bb886a80bab974')

    def test_both_streams_place_tag3_at_wire5(self):
        c = wire().encode_c(1, b'')
        s = wire().encode_s(1, b'')
        self.assertEqual(c[5], ((0x445 ^ 0x88888888) >> 24) & 0xFF)  # c 流首 tag
        self.assertEqual(s[5], ((0x889 ^ 0x88888888) >> 24) & 0xFF)  # s 流首 tag

    def test_wire_maps_match_documented_tables(self):
        self.assertEqual(pw.WIRE_C[1], ('cmd.lo ^ c2_key', '編碼前框 [4]'))
        self.assertEqual(pw.WIRE_C[7], ('len.lo ^ c2_key', '編碼前框 [6]'))
        self.assertEqual(pw.WIRE_S[2], ('len.lo ^ s2_key', '編碼前框 [6]'))
        self.assertEqual(pw.WIRE_S[0], ('cmd.hi ^ s2_key', '編碼前框 [5]'))


class RoundTrip(TestCase):
    def test_c_and_s_all_body_lengths(self):
        for skey, ckey in ((0x12345678, 0x9ABCDEF0), (1, 2), (0, 0), (0xFFFFFFFF, 0xFFFFFFFF)):
            client, server = wire(skey, ckey), wire(skey, ckey)
            for n in range(25):
                body = bytes((i * 7 + 3) & 0xFF for i in range(n))
                self.assertEqual(server.decode_c(client.encode_c(1003, body)), ('ok', 1003, body))
                self.assertEqual(client.decode_s(server.encode_s(2001, body)), ('ok', 2001, body))

    def test_streams_interleave_independently(self):
        client, server = wire(), wire()
        for i in range(5):
            self.assertEqual(server.decode_c(client.encode_c(i, b'x' * i))[0], 'ok')
            self.assertEqual(client.decode_s(server.encode_s(100 + i, b'y' * i))[0], 'ok')

    def test_tail_xor_uses_stacked_keys(self):
        # body 3 B: first 2 bytes with c2, third with c3 — both XORs must land.
        w = wire()
        body = b'\xff\xff\xff'
        pkt = w.encode_c(1, body)
        k2, k3 = 0x1111, 0x11  # c2/c3 初值；k4 不影響 3-byte 尾
        self.assertEqual(pkt[8] ^ (k2 & 0xFF), 0xFF)
        self.assertEqual(pkt[9] ^ (k2 >> 8), 0xFF)
        self.assertEqual(pkt[10] ^ k3, 0xFF)

    def test_evolution_after_two_packets(self):
        w = wire()
        w.encode_c(0, b'')
        w.encode_c(0, b'')
        self.assertEqual((w.c1, w.c2, w.c3, w.c4), (0x1C, 0x1114, 0x24, 0x11111CD4))
        self.assertEqual(w.c_inc, [7, 3, 0xB, 0x401])
        self.assertEqual(w.s1, 0xBB)  # s 流未動

    def test_bad_tag_rejected_and_counter_moves(self):
        client, server = wire(7, 9), wire(7, 9)
        bad = bytearray(client.encode_c(5, b'ab'))
        bad[3] ^= 1
        self.assertEqual(server.decode_c(bytes(bad))[0], 'badtag')
        self.assertEqual(server.c_recv, client.c_send)
        self.assertEqual(server.c_recv, client.c_init + 1)

    def test_short_frames(self):
        client, server = wire(7, 9), wire(7, 9)
        pkt = client.encode_c(5, b'abcd')
        self.assertEqual(server.decode_c(pkt[:7])[0], 'short')
        self.assertEqual(server.decode_c(pkt[:10])[0], 'short')

    def test_plain_mode_frame_keeps_id_at_four(self):
        # m_bDecrypt=0 時 DecodePacket 直接讀 [4..5]；編碼前框的形狀。
        frame = bytes(4) + (1003).to_bytes(2, 'little') + (3).to_bytes(2, 'little') + b'abc'
        self.assertEqual(int.from_bytes(frame[4:6], 'little'), 1003)
        self.assertEqual(int.from_bytes(frame[6:8], 'little'), 3)


class Evidence(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = '\n'.join(source())

    def test_initialize_instance_signature(self):
        self.assertIn('CTCPPacketCoder::InitializeInstance(int this, int skey, int ckey)', self.text)

    def test_recovered_constants_present(self):
        for needle in (
            '*(_DWORD *)(this + 152) = 1942215;',
            '*(_DWORD *)(this + 164) = 25;',
            '*(_DWORD *)(this + 176) = 7;',
            '*(_BYTE *)(this + 248) = 5;',
            '*(_WORD *)(this + 250) = 1;',
            '*(_BYTE *)(this + 252) = 9;',
            '*(_DWORD *)(this + 264) = 1023;',
            '*(_BYTE *)(this + 268) = 31;',
            '*(_WORD *)(this + 270) = 12;',
            '*(_BYTE *)(this + 276) = 3;',
            '*(_DWORD *)(this + 280) = 11;',
            '*(_DWORD *)(this + 292) = 5;',
            '*(_DWORD *)(this + 312) = 21;',
            '*(_DWORD *)(this + 364) = 27;',
            '*(_DWORD *)(this + 368) = 5;',
        ):
            self.assertIn(needle, self.text)

    def test_tag_counter_inits(self):
        self.assertIn('*(_DWORD *)(this + 144) = *(_DWORD *)(this + 84) & 0xFFF;', self.text)
        self.assertIn('result = *(_DWORD *)(this + 144) ^ 0xCCC;', self.text)

    def test_evolution_in_both_functions(self):
        self.assertIn('*(_DWORD *)(this + 104) += (*(_DWORD *)(this + 264))++', self.text)
        self.assertIn('*(_DWORD *)(this + 132) += (*(_DWORD *)(this + 280))++', self.text)

    def test_checktag_failure_log(self):
        self.assertIn('LogOut_CheckTag_Failed', self.text)


class PacketDefTest(TestCase):
    """old_sourcefile/PacketDef.h structural audit — see tools/audit/packet_def.py."""

    @classmethod
    def setUpClass(cls):
        import packet_def as pd
        from legacy import artifact
        cls.pd = pd
        cls.parsed = pd.parse(artifact('PacketDef.h'))

    def test_inventory(self):
        active, empty, expr, commented, macros = self.parsed
        self.assertEqual(len(active), 438)
        self.assertEqual(len(macros), 43)  # B_BUF_*/B_PACKET_*/B_COM_*/B_P2P_*
        self.assertEqual(len(expr), 5)  # ERROR_ANTICPSVR_* two-op expressions
        self.assertEqual({name for _, name, _, _ in empty}, {'_PACKETDEF_H__', 'HOST_PROGRESS_GAME'})
        self.assertEqual(len(commented), 7)

    def test_duplicate_names_are_same_value(self):
        active = self.parsed[0]
        by_name = defaultdict(list)
        for rec in active:
            by_name[rec[1]].append(rec)
        dupes = {n for n, rs in by_name.items() if len(rs) > 1}
        self.assertEqual(dupes, {
            'C2S_REQ_L_USERLIST', 'C2S_FS_AVATAR_SELECT_REQ', 'C2S_GAME_START_HALFTIME_REQ',
            'C2S_EXIT_ITEMPAGE_REQ', 'S2C_EXIT_ITEMPAGE_RES', 'S2C_MONEY_CHANGE_RES',
        })
        for name in dupes:
            self.assertEqual(len({r[2] for r in by_name[name]}), 1, name)

    def test_collisions(self):
        active = self.parsed[0]
        by_value = defaultdict(set)
        for _, name, value, _, _ in active:
            by_value[value].add(name)
        collisions = {v for v, names in by_value.items() if len(names) > 1}
        self.assertEqual(collisions, {
            20, 32, 40,  # MAX_* length constants sharing values
            1003, 1004, 1013, 1014, 1023, 1024,  # field vs lobby cross-family
            6059, 6071, 6083,  # lobby naming slips
            6611,  # C2H_PG_BACKCOURTVIOLATION vs H2C_PG_NEXTQUARTERREADY
            9001, 9002,  # hole punching, same message both ways
        })


class HandshakeKeyTest(TestCase):
    """The 11 body's +3/+7 dwords are masked with sub_5C8D60's two constants
    (IDA L319603) before InitializeInstance — see packet-wire.md."""

    MASK_SKEY = 0x453AB2F9  # 1161474809
    MASK_CKEY = 0x177EEA12  # 394193426

    def test_unmask_roundtrip(self):
        skey, ckey = 0x12345678, 0x9ABCDEF0
        body = bytes(3) + struct.pack('<II', skey ^ self.MASK_SKEY, ckey ^ self.MASK_CKEY) + bytes(8)
        self.assertGreaterEqual(len(body), 16)  # ProcessCoderPacket requires usPacketLen >= 16
        got_s = struct.unpack('<I', body[3:7])[0] ^ self.MASK_SKEY
        got_c = struct.unpack('<I', body[7:11])[0] ^ self.MASK_CKEY
        self.assertEqual((got_s, got_c), (skey, ckey))
        wire = pw.TCPWire(got_s, got_c)
        self.assertEqual(wire.encode_c(1003, b'\x01\x02\x03').hex(), 'cdfa888c11881212101312')

    def test_masks_pinned_in_binary(self):
        from client import source
        src = '\n'.join(source())
        self.assertIn('*a1 = 1161474809;', src)
        self.assertIn('*a2 = 394193426;', src)


class DPMModelTest(TestCase):
    """CUDPClient::Send_DPM double-send arithmetic — see tools/audit/udp_client.py."""

    @classmethod
    def setUpClass(cls):
        import udp_client
        cls.uc = udp_client

    def _run(self, n, losses=()):
        tx = self.uc.DPMSender()
        rx = self.uc.DPMReceiver()
        calls = [tx.send(bytes([i])) for i in range(1, n + 1)]
        for i, call in enumerate(calls):
            if i not in losses:
                rx.accept(call)
        return rx.delivered

    def test_ids_wrap_and_skip_zero(self):
        tx = self.uc.DPMSender()
        self.assertEqual(tx.gen(), 1)
        tx.pid = 65534
        self.assertEqual(tx.gen(), 1)  # >65534 → 1, never 0
        self.assertNotEqual(tx.gen(), 0)

    def test_no_loss_delivers_each_id_once(self):
        delivered = self._run(5)
        self.assertEqual([pid for pid, _ in delivered], [1, 2, 3, 4, 5])

    def test_single_call_loss_recovers_all(self):
        for lost in range(1, 5):
            delivered = self._run(6, losses={lost})
            self.assertEqual([pid for pid, _ in delivered], [1, 2, 3, 4, 5, 6], f'lost call {lost}')

    def test_two_consecutive_losses_drop_middle_only(self):
        delivered = self._run(6, losses={2, 3})
        self.assertEqual([pid for pid, _ in delivered], [1, 2, 4, 5, 6])

    def test_duplicate_first_copy_wins(self):
        tx = self.uc.DPMSender()
        rx = self.uc.DPMReceiver()
        call = tx.send(b'first')
        rx.accept(call)
        rx.accept(call)  # redelivery of the same call
        self.assertEqual(rx.delivered, [(1, b'first')])

    def test_facts_pinned_to_surviving_files(self):
        texts = {name: self.uc.artifact(name) for name in self.uc.DIGESTS}
        for area, claim, needle, src in self.uc.FACTS:
            self.assertIn(needle, texts[src], f'{area}: {claim}')


class FSCommonTest(TestCase):
    """FS*Common body vocabulary — see tools/audit/fs_common.py and fs-common.md."""

    @classmethod
    def setUpClass(cls):
        import fs_common
        from legacy import artifact
        cls.fc = fs_common
        cls.consts = {}
        cls.structs = []
        for name in fs_common.HEADERS:
            text = artifact(name)
            cls.consts.update(fs_common.constants(text))
            cls.structs += fs_common.structs(name, text, cls.consts)

    def test_gamekey_constant_and_binary_sites(self):
        self.assertEqual(self.consts.get('GAMEKEY'), '"A187FC0631150D53"')
        self.assertEqual(self.fc.GAMEKEY, 'A187FC0631150D53')
        self.assertGreaterEqual('\n'.join(source()).count('A187FC0631150D53'), 13)

    def test_auth_length_constants(self):
        self.assertEqual(self.consts['MAX_USERID_LENGTH'], '14')
        self.assertEqual(self.consts['MAX_PASSWORD_LENGTH'], '8')
        self.assertEqual(self.consts['MAX_USERKEY_LENGTH'], '32')
        self.assertEqual(self.consts['MAX_LOGINKEY_LENGTH'], '36')
        self.assertEqual(self.consts['MAX_GAMEKEY_LENGTH'], '16')

    def test_struct_widths(self):
        packed = {s['tag']: s['packed'] for s in self.structs}
        self.assertEqual(packed['_SFSGameIDInfo'], 27)  # BYTE+int+char[14]+int+int
        self.assertEqual(packed['SFSUDPCheckInfo'], 31)  # char[15]+4*int
        self.assertEqual(packed['SCharacterSlotInfo'], 28)  # 7 ints
        self.assertEqual(packed['SRankInfo'], 27)  # 2*int+char[15]+int

    def test_structs_unique_and_complete(self):
        tags = [s['tag'] for s in self.structs]
        self.assertEqual(len(tags), 42)
        self.assertEqual(len(set(tags)), 42)

    def test_gap_ids_match_published_table(self):
        self.assertEqual(len(self.fc.GAPS), 42)
        self.assertEqual(len(set(self.fc.GAPS)), 42)


class SecondaryObserverTest(TestCase):
    """CObserverSystem sub-line dispatch and 9005 lag threshold — see packets.secondary
    and docs/generated/secondary.md."""

    LINES: ClassVar[dict[int, str]] = {
        930177: 'case 0x232Du',
        930249: 'case 0x232Eu',
        930252: 'case 0x232Fu',
        930255: 'case 0x2329u',
        930004: 'v5 = 144;',
        930009: '= 10;',
        930089: '*(this + 21) = 10;',
    }

    @classmethod
    def setUpClass(cls):
        cls.lines = source()

    def test_dispatch_cases_pinned(self):
        for lineno, needle in self.LINES.items():
            self.assertIn(needle, self.lines[lineno], f'L{lineno}')  # source() is 1-indexed

    def test_lag_threshold_adaptive(self):
        block = '\n'.join(self.lines[930177:930248])
        self.assertIn('*(_DWORD *)(this + 84) = 10;', block)  # threshold starts at 10 ms
        self.assertIn('if ( v16 > 0x64 )', block)  # only >100 ms lateness is sampled
        self.assertIn('*(_DWORD *)(this + 92) > 0x14u', block)  # needs >20 samples
        self.assertIn('0x5DC', block)  # re-evaluate every 1500 ms
        self.assertIn('200 * v12 / 0x64u', block)  # threshold ← 200% of average lateness
        self.assertIn('90 * *(_DWORD *)(this + 84) / 0x64u', block)  # 90% floor
        self.assertIn('= 2000;', block)  # cap 2000 ms
        self.assertIn('*(_DWORD *)(this + 76) = GetTickCount() - v18;', block)  # resync

    def test_open_fourway_absent_from_binary(self):
        blob = '\n'.join(self.lines)
        for token in ('0x2332', '0x2333', '0x2334', '0x2335', 'CLIENT_OPEN', 'HOST_OPEN'):
            self.assertNotIn(token, blob, token)

    def test_observer_system_identity(self):
        blob = '\n'.join(self.lines)
        self.assertIn('CObserverSystem::`vftable\'', blob)
        self.assertIn('unk_11B14B8', blob)


class OneSidedIdsTest(TestCase):
    """Second sweep over peer.md's 7 one-sided inner IDs — see docs/peer.md
    「單邊 ID 的第二次掃描」: the 67xx main-line send family, the 6707 cross-space
    duality, and the UI fourth consumer layer."""

    @classmethod
    def setUpClass(cls):
        cls.lines = source()
        cls.blob = '\n'.join(cls.lines)

    def test_mainline_67xx_send_family(self):
        for needle in (
            'sub_C6E600(6707, 0, v1)', 'sub_C6E600(6721, 0, v1)', 'sub_C6E600(6737, 0, v1)',
            'sub_C6E600(6709,', 'sub_C6E600(6717,', 'sub_C6E600(6719,', 'sub_C6E600(6723,',
        ):
            self.assertIn(needle, self.blob, needle)

    def test_init_burst_order(self):
        window = '\n'.join(self.lines[507007:507010])  # 1-indexed source(): L507007–L507009
        self.assertLess(window.index('sub_76D250();'), window.index('sub_76D1A0();'))
        self.assertLess(window.index('sub_76D1A0();'), window.index('sub_76D410((int)v5[114]);'))

    def test_event_driven_empty_6707(self):
        self.assertIn('return sub_76D6C0();', self.blob)  # case 3, dword nonzero
        self.assertIn('return sub_76D770(1);', self.blob)  # case 1, byte nonzero

    def test_6707_cross_space_duality(self):
        self.assertIn('sub_C6E600(6707, 0, v1)', self.blob)  # main-line: empty
        peer = (Path(__file__).resolve().parents[2] / 'docs/generated/peer.md').read_text(encoding='utf-8')
        self.assertIn('i,d,i,f×24', peer)  # inner: 108 B

    def test_ui_fourth_layer_dispatch(self):
        for needle in ('case 6742:', 'case 6728:', 'case 6730:', 'if ( a2 == 6706 )'):
            self.assertIn(needle, self.blob, needle)
        self.assertIn('CInterfaceLayer_SpecialTeamList', self.blob)

    def test_6616_reader_virtual_only(self):
        self.assertEqual(self.blob.count('sub_A36680('), 2)  # declaration + definition, no direct caller

    def test_negative_sweep(self):
        for value in (1036, 1037, 6623, 6662, 6616):
            hexed = f'0x{value:X}'
            self.assertNotRegex(self.blob, rf'case {value}\b', f'{value} case')
            self.assertNotRegex(self.blob, rf'== {value}\b', f'{value} ==')
            self.assertNotRegex(self.blob, rf'case {hexed}[uU]?\b', f'{hexed} case')


class ObserverConfigTest(TestCase):
    """8066/8072 observer config and the 9002 two-DWORD payload source — see
    docs/peer.md §6「9002 載荷的來源：主線 8066/8072 與觸發點」."""

    @classmethod
    def setUpClass(cls):
        cls.lines = source()
        cls.blob = '\n'.join(cls.lines)

    def test_8066_body_parse_offsets(self):
        window = '\n'.join(self.lines[647838:647849])  # 1-indexed source(): L647838–L647848
        self.assertLess(window.index('v54 = *(_DWORD *)a2;'),
                        window.index('v51 = *(_DWORD *)(a2 + 4);'))
        self.assertLess(window.index('v51 = *(_DWORD *)(a2 + 4);'),
                        window.index('v55 = *(_DWORD *)(a2 + 8);'))
        self.assertLess(window.index('v55 = *(_DWORD *)(a2 + 8);'),
                        window.index('v56 = *(_WORD *)(a2 + 28);'))
        self.assertLess(window.index('v56 = *(_WORD *)(a2 + 28);'),
                        window.index('v53 = *(_DWORD *)(a2 + 30);'))

    def test_8066_status_code_table(self):
        window = '\n'.join(self.lines[647855:647897])  # L647855–L647896
        for case, key in (
            ('case -21:', 'T_MSG_MATCH_072'),
            ('case -20:', 'T_MSG_TOURNAMENT_014'),
            ('case -3:', 'T_MSG_OBSERVE_003'),
            ('case -2:', 'T_MSG_OBSERVE_002'),
            ('case -1:', 'T_MSG_OBSERVE_001'),
        ):
            self.assertLess(window.index(case), window.index(key), case)

    def test_obs_dword_pair_written(self):
        window = '\n'.join(self.lines[647955:647957])  # L647955–L647956
        self.assertLess(window.index('v28[5] = v51;'), window.index('v28[6] = v26;'))

    def test_9002_body_is_the_two_dwords(self):
        self.assertIn('sub_C6E8E0(9002, (char *)v8 - (char *)v7, v7);', self.blob)
        self.assertIn(
            'sub_B0B0A0(v36, (char *)v36 + 32, *((_WORD *)v36 + 24), v36[5], v36[6]);',
            self.blob)

    def test_dispatch_1f82_and_8072(self):
        self.assertIn('case 0x1F82u:\n      sub_8ADB50(this, (int)a3, a4);', self.blob)
        self.assertIn('case 8072:\n            sub_83CFA0((_DWORD **)this, (__int128 *)a3, a4);',
                      self.blob)

    def test_specialteam_event_triggers(self):
        window = '\n'.join(self.lines[510006:510020])  # L510006–L510019
        self.assertLess(window.index('return sub_76D770(1);'),
                        window.index('return sub_76D6C0();'))

    def test_b0aee0_empty_9000_and_refill(self):
        self.assertIn('sub_C6E8E0(9000, 0, v8);', self.blob)
        self.assertIn('*(this + 12 * i + j + 25) = 720895;', self.blob)

    def test_pump_and_teardown(self):
        pump = '\n'.join(self.lines[825902:825918])  # L825902–L825917
        self.assertLess(pump.index('sub_B0B290((int)v2);'), pump.index('sub_B0B960(v4, v8, v13)'))
        self.assertIn('(*this + 252)', pump)
        teardown = '\n'.join(self.lines[827773:827776])  # L827773–L827775
        self.assertIn('sub_B0B210(v4);', teardown)


class ObserverFeedersTest(TestCase):
    """Main-line feeder messages into CObserverSystem — see docs/peer.md §7
    「主線餵入器：觀戰視角的房間與名冊」: 4010/6017/6030/6835/6896/7301/8070."""

    @classmethod
    def setUpClass(cls):
        cls.lines = source()
        cls.blob = '\n'.join(cls.lines)

    def test_lobby_dispatch_feeder_cases(self):
        window = '\n'.join(self.lines[454310:454645])
        for label in ('case 4010:', 'case 6017:', 'case 6835:', 'case 6896:',
                      'case 8070:', 'case 7301:'):
            self.assertIn(label, window, label)

    def test_process_roomuserlist_identity(self):
        self.assertIn('"ObserverSystem.cpp", "CObserverSystem::Process_RoomUserList"',
                      self.lines[930524])
        self.assertIn('[ObserverSystem] RoomUser Count : %d', self.lines[930819])

    def test_roomuserlist_type_order(self):
        window = '\n'.join(self.lines[930743:930834])  # L930743–L930833
        self.assertLess(window.index('case 2:'), window.index('case 3:'))
        self.assertLess(window.index('case 3:'), window.index('case 4:'))
        self.assertIn('*k = 1;', window)  # type 0 marks every user present

    def test_initialgame_per_user_fields(self):
        window = '\n'.join(self.lines[931146:931166])  # L931146–L931165
        self.assertLess(window.index('((_BYTE *)v25 + 712)'), window.index('((_BYTE *)v25 + 713)'))
        self.assertLess(window.index('((_BYTE *)v25 + 713)'), window.index('+ 179)'))
        self.assertIn('v25[4 * j + 52] = *(_DWORD *)Src', window)  # 14-dword mirror
        self.assertIn('v36 + 4 * j + 40', window)  # local-player copy at session+4056

    def test_matrix_clear_then_accumulate(self):
        self.assertIn('memset((void *)(result + 108), 0, 0x230u)', self.lines[931030])
        self.assertIn('v12[28 * LODWORD(v9) + 108 + 4 * LODWORD(v10)]', self.lines[931048])

    def test_ack_6895_from_observer(self):
        self.assertIn('result = sub_C6E600(6895, 0, v1);', self.lines[931376])

    def test_6744_gated_pairs(self):
        split6030 = '\n'.join(self.lines[454399:454410])
        self.assertIn('sub_B0D6D0(', split6030)
        self.assertIn('sub_70FC30(', split6030)
        split6835 = '\n'.join(self.lines[454570:454578])
        self.assertIn('sub_B0D500(', split6835)
        self.assertIn('sub_70FA50(', split6835)

    def test_change_matrix_gate(self):
        window = '\n'.join(self.lines[931340:931356])  # L931340–L931355
        self.assertLess(window.index('++*((_WORD *)v4 + 1);'), window.index('*v4 = v12;'))

    def test_packetdef_names_for_feeders(self):
        defs = (Path(__file__).resolve().parents[2] / 'old_sourcefile/PacketDef.h'
                ).read_text(encoding='latin-1')
        for name, value in (('S2C_ROOM_INFO_IN_ROOM', '4010'), ('S2C_TEAM_MEMBER_RES', '6017'),
                            ('S2C_INITIALGAME_REQ', '6030'), ('S2C_TEAM_INFO_IN_ROOM', '7301')):
            line = next(ln for ln in defs.splitlines() if name in ln)
            self.assertTrue(line.rstrip().endswith(value), line)


class ObserveRequestTest(TestCase):
    """8065 observe request, 6896 full layout and the session context map — see
    docs/peer.md §8「觀戰請求與 session 語境」."""

    @classmethod
    def setUpClass(cls):
        cls.lines = source()
        cls.blob = '\n'.join(cls.lines)

    def test_8065_two_selectors(self):
        sel0 = '\n'.join(self.lines[468515:468531])  # sub_712F50: L468515–L468530
        sel1 = '\n'.join(self.lines[468539:468555])  # sub_713080: L468539–L468554
        self.assertIn('Src = 0;', sel0)
        self.assertIn('Src = 1;', sel1)
        for window in (sel0, sel1):
            self.assertIn('sub_C6E600(8065,', window)
            self.assertIn('+ 6744) = 1;', window)

    def test_event_3107_3108_triggers(self):
        self.assertIn('case 3107:', self.lines[453046])
        self.assertIn('sub_712F50(', self.lines[453050])
        self.assertIn('case 3108:', self.lines[453019])
        self.assertIn('sub_713080(', self.lines[453023])

    def test_6896_slot_remap_rules(self):
        window = '\n'.join(self.lines[931473:931526])  # L931473–L931525
        self.assertLess(window.index('v35 == 1 && v29 == -1'),
                        window.index('v36 == 1 && v41 == -1'))
        self.assertLess(window.index('v36 == 1 && v41 == -1'),
                        window.index('v36 == 2 && v38 =='))
        self.assertIn('v39 += 3;', window)

    def test_6896_consumes_and_clears_list(self):
        self.assertIn('sub_726170((void ***)v14 + 169);', self.lines[931580])

    def test_session_context_samples(self):
        self.assertIn('% 100 != 2 && v16 != 0', self.lines[930893])  # +3888 mode check
        self.assertIn('(_DWORD *)(v9 + 4740) & 0x10', self.lines[828373])  # flag bit

    def test_flag_pair_reset_on_scene_exit(self):
        window = '\n'.join(self.lines[573807:573810])  # L573807–L573809
        self.assertLess(window.index('+ 6744) = 0;'), window.index('+ 6745) = 0;'))

    def test_8066_four_handler_copies(self):
        for handler in ('sub_709670(', 'sub_8ADB50(', 'sub_8C0F50(', 'sub_8CFD80('):
            self.assertIn(handler, self.blob, handler)


class TwinDivergenceTest(TestCase):
    """6017 Process_RoomUserList three-copy comparison — see docs/peer.md §9
    「6017 三副本對照與讀法分歧」: type-2 wire layout diverges (35 B vs 39 B)."""

    @classmethod
    def setUpClass(cls):
        cls.lines = source()
        cls.blob = '\n'.join(cls.lines)

    def test_case2_room_and_vsl_layout(self):
        for window in ('\n'.join(self.lines[579930:579965]),   # Room sub_813C60
                       '\n'.join(self.lines[880955:880995])):  # VSLobby sub_AA1BB0
            self.assertLess(window.index('+ 176)'), window.index('+ 354)'), '176<354')
            self.assertLess(window.index('+ 354)'), window.index('+ 355)'), '354<355')
            self.assertLess(window.index('+ 355)'), window.index('+ 12)'), '355<12')
            self.assertLess(window.index('+ 12)'), window.index('+ 174)'), '12<174')

    def test_case2_observer_layout(self):
        window = '\n'.join(self.lines[930743:930766])  # Observer sub_B0BE80
        self.assertLess(window.index('+ 176)'), window.index('+ 12)'), '176<12')
        self.assertLess(window.index('+ 12)'), window.index('+ 174)'), '12<174')
        self.assertLess(window.index('+ 174)'), window.index('+ 230)'), '174<230')
        self.assertLess(window.index('+ 230)'), window.index('+ 231)'), '230<231')

    def test_case2_layouts_disagree(self):
        room = '\n'.join(self.lines[579930:579965])
        observer = '\n'.join(self.lines[930743:930766])
        self.assertNotIn('+ 230)', room)  # Room stops at 174 (35 B)
        self.assertNotIn('+ 354)', observer)  # Observer skips the words (39 B)

    def test_case1_shared_field_order(self):
        for window in ('\n'.join(self.lines[579339:579362]),   # Room
                       '\n'.join(self.lines[880635:880658]),   # VSLobby
                       '\n'.join(self.lines[930543:930566])):  # Observer
            self.assertLess(window.index('+ 184)'), window.index('+ 176)'), '184<176')
            self.assertLess(window.index('+ 176)'), window.index('+ 354)'), '176<354')
            self.assertLess(window.index('+ 354)'), window.index('+ 355)'), '354<355')

    def test_mailbox_gate_in_both_ui_copies(self):
        room = '\n'.join(self.lines[579940:579946])
        vsl = '\n'.join(self.lines[880970:880978])
        for window in (room, vsl):
            self.assertIn('6699', window)
            self.assertIn('button_mailbox', window)

    def test_pump_fallback_empty_8063(self):
        window = '\n'.join(self.lines[825919:825930])  # L825919–L825929
        self.assertIn('6744', window)
        self.assertIn('sub_C6E600(8063, 0, v9);', window)

    def test_selector2_third_value(self):
        self.assertIn('v7[0] = 2;', self.lines[647760])
        self.assertIn('v28[0] = 2;', self.lines[652689])

    def test_room_copy_extras(self):
        for needle in ('RoomUserList.log', 'EVENT_FACE_14', 'iChief = %d'):
            self.assertIn(needle, self.blob, needle)


class Case1LayoutTest(TestCase):
    """6017 case-1 full layout with field names from RoomUserList.log — see
    docs/peer.md §10「6017 case-1 全佈局與欄位命名」."""

    NAMED = ('GameID', 'iChief', 'btUserSex', 'btInPCRoom', 'iLevel', 'iPosition',
             'iCharacterType', 'iFace', 'iHeight', 'iClubNum', 'iEmblemNum',
             'iClubGrade', 'iUniformNum', 'iClubLogo', 'iSlotNum')

    @classmethod
    def setUpClass(cls):
        cls.lines = source()
        cls.blob = '\n'.join(cls.lines)

    def test_field_names_from_log(self):
        for name in self.NAMED:
            self.assertIn(f'{name} : %', self.blob, name)

    def test_log_order_matches_read_order(self):
        window = '\n'.join(self.lines[579424:579512])  # Room log block
        order = ('iChief', 'btUserSex', 'btInPCRoom', 'iLevel', 'iPosition',
                 'iCharacterType', 'iFace', 'iHeight', 'iClubNum', 'iEmblemNum',
                 'iClubGrade', 'iUniformNum', 'iClubLogo', 'iSlotNum')
        positions = [window.index(f'{name} : %') for name in order]
        self.assertEqual(positions, sorted(positions), order)

    def test_case1_header_field_order(self):
        window = '\n'.join(self.lines[930543:930573])  # Observer header
        keys = ('+ 184)', '+ 176)', '+ 354)', '+ 355)', '+ 171)', '+ 244)',
                '+ 173)', '+ 172)', '+ 6)', '+ 7)', '+ 8)')
        positions = [window.index(key) for key in keys]
        self.assertEqual(positions, sorted(positions), keys)

    def test_case1_tail_agreement(self):
        for window in ('\n'.join(self.lines[579392:579418]),   # Room
                       '\n'.join(self.lines[880691:880717]),   # VSLobby
                       '\n'.join(self.lines[930591:930617])):  # Observer
            tail = ('+ 226)', '+ 227)', '+ 228)', '+ 229)',
                    '+ 12)', '+ 174)', '+ 230)', '+ 231)', '+ 248)', '+ 249)')
            positions = [window.index(key) for key in tail]
            self.assertEqual(positions, sorted(positions), tail)

    def test_item_wire_is_single_dword(self):
        window = '\n'.join(self.lines[930573:930591])  # Observer item loop
        self.assertIn('v50 = *(_DWORD *)Src;', window)
        self.assertIn('sub_45D420(', window)  # list insert after the single read


class TailDivergenceTest(TestCase):
    """6030 tail divergence + 6835 agreement + read-only phase +4760 — see
    docs/peer.md §11「6030/6835 副本對照與 +4760 相位」."""

    @classmethod
    def setUpClass(cls):
        cls.lines = source()
        cls.blob = '\n'.join(cls.lines)

    def test_6030_tail_klist_general_only(self):
        general = '\n'.join(self.lines[467487:467503])   # sub_70FC30
        observer = '\n'.join(self.lines[931188:931197])  # sub_B0D6D0
        self.assertIn('Str1[k + 4] = *(_DWORD *)Src;', general)
        self.assertIn('v23[1732] = v22;', general)
        self.assertIn('sub_B0DE10(v28);', observer)
        self.assertNotIn('Str1[k + 4]', observer)

    def test_6030_per_item_agreement(self):
        for window in ('\n'.join(self.lines[467401:467445]),   # sub_70FC30
                       '\n'.join(self.lines[931123:931165])):  # sub_B0D6D0
            self.assertIn('0xFu);', window)          # 15 B name
            self.assertIn('j < 14', window)          # 14 d array
            self.assertEqual(window.count('Src = (char *)Src + 1;'), 2)

    def test_6835_three_copies_agree(self):
        for window in ('\n'.join(self.lines[467288:467312]),   # sub_70FA50
                       '\n'.join(self.lines[870917:870941]),   # sub_A8BD00
                       '\n'.join(self.lines[931025:931052])):  # sub_B0D500
            self.assertIn('0, 0x230u);', window)          # memset 20x7
            self.assertIn('28 * LODWORD(', window)        # sparse triplet write

    def test_phase_4760_is_read_only(self):
        self.assertNotIn('4760) = ', self.blob)  # zero direct writes
        self.assertIn('4760) == 1', self.blob)   # phase gates are reads
        self.assertIn('4760) == 2', self.blob)
        window = '\n'.join(self.lines[138373:138430])  # sub_447BA0 camera selector
        self.assertIn('v4 == 1', window)
        self.assertIn('v4 == 2', window)


class FourCopyTest(TestCase):
    """8066 four-copy comparison (missing branch) — see docs/peer.md
    §12「8066 四副本對照（缺分支第三例）」."""

    WINDOWS = (  # (name, first, last) 1-indexed body ranges
        ('lobby', 464483, 464640),        # sub_709670  CInterfaceLayer_Lobby
        ('tournament', 647775, 647990),   # sub_8ADB50  CInterfaceLayer_Tournament
        ('matchlist', 657024, 657210),    # sub_8C0F50  CInterfaceLayer_TournamentMatchList
        ('wholelist', 664205, 664400),    # sub_8CFD80  CInterfaceLayer_TOTournamentWholeList
    )

    @classmethod
    def setUpClass(cls):
        cls.lines = source()
        cls.views = {name: '\n'.join(cls.lines[a - 1:b])
                     for name, a, b in cls.WINDOWS}

    def test_wire_parse_identical(self):
        for name, window in self.views.items():
            offsets = ('a2 + 4)', 'a2 + 8)', 'a2 + 12)', 'a2 + 28)', 'a2 + 30)')
            positions = [window.index(off) for off in offsets]
            self.assertEqual(positions, sorted(positions), name)

    def test_case_set_divergence(self):
        for name, window in self.views.items():
            if name == 'matchlist':
                self.assertNotIn('T_MSG_TOURNAMENT_014', window, name)
                self.assertNotIn('case -20:', window, name)
            else:
                self.assertIn('T_MSG_TOURNAMENT_014', window, name)
                self.assertIn('case -20:', window, name)

    def test_status_mapping_uniform(self):
        for name, window in self.views.items():
            for msg in ('T_MSG_MATCH_072', 'T_MSG_OBSERVE_001', 'T_MSG_OBSERVE_002',
                        'T_MSG_OBSERVE_003'):
                self.assertIn(msg, window, f'{name}:{msg}')

    def test_4812_only_tournament(self):
        for name, window in self.views.items():
            if name == 'tournament':
                self.assertIn('+ 4812) = 4;', window, name)
                self.assertIn('+ 4812) = 10;', window, name)
            else:
                self.assertNotIn('4812', window, name)


class RemnantScanTest(TestCase):
    """Missing-header remnant scan — see docs/missing-structures.md
    「缺檔結構殘跡掃描：復原等級全表」."""

    @classmethod
    def setUpClass(cls):
        cls.lines = source()
        cls.blob = '\n'.join(cls.lines)
        root = Path(__file__).resolve().parents[2]
        cls.freestyle = (root / 'old_sourcefile' / 'FreeStyle.h').read_text(
            encoding='utf-8', errors='replace')
        usage = [(root / 'old_sourcefile' / name).read_text(
            encoding='utf-8', errors='replace')
            for name in ('CTCPClient.cpp', 'CUDPClient.cpp')]
        cls.usage = '\n'.join(usage)

    def test_lurker_timer_binary_recovery(self):
        for needle in ('CLurkerTimer::`vftable\'', 'sub_C74440',
                       'QueryPerformanceFrequency', 'GetTickCount()',
                       'dword_11FAA64'):
            self.assertIn(needle, self.blob, needle)

    def test_interface_fragments_from_usage(self):
        for needle in ('GetAndRmoveListHead', 'PushList', 'InSendQueue',
                       'SendDPMTo', 'GetBaseRTO', 'FindObj', 'AddObj',
                       'RemoveObj', 'SetPeerID'):
            self.assertIn(needle, self.usage, needle)

    def test_packet_constant_names(self):
        for needle in ('PACKET_TYPE_CONN', 'PACKET_TYPE_DISCONN',
                       'PACKET_TYPE_SYSTEM', 'PACKET_TYPE_DPM',
                       'PEERID_INVALID', 'PEERID_SERVER', 'PEERID_CLIENT'):
            self.assertIn(needle, self.usage, needle)

    def test_freestyle_h_struct_fields(self):
        for needle in ('m_usPacketType', 'm_usFromPeerID', 'm_usToPeerID',
                       'usaLostDPMPacketID[10]', 'bIsRetransmited',
                       'dwCurRTT', 'm_PacketBuffer[16384]'):
            self.assertIn(needle, self.freestyle, needle)


class CrossValidationTest(TestCase):
    """Recovered Composer/Decomposer fields vs the live UDP 20-byte header —
    see docs/missing-structures.md「與 UDP 20-byte 頭對質」."""

    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[2]
        old = root / 'old_sourcefile'
        cls.coder = (old / 'CUDPPacketCoder.cpp').read_text(
            encoding='utf-8', errors='replace')
        cls.coder_h = (old / 'CUDPPacketCoder.h').read_text(
            encoding='utf-8', errors='replace')
        cls.freestyle = (old / 'FreeStyle.h').read_text(
            encoding='utf-8', errors='replace')

    def test_udp_header_eight_fields(self):
        for needle in ('pBuffer))\t\t^= m_Key4', 'pBuffer + 4', 'pBuffer + 6',
                       'pBuffer + 8', 'pBuffer + 10', 'pBuffer + 14',
                       'pBuffer + 16', 'pBuffer + 18'):
            self.assertIn(needle, self.coder, needle)
        self.assertIn('CertCode', self.coder)
        self.assertIn('DataLength', self.coder)

    def test_to_peerid_not_on_wire(self):
        self.assertNotIn('ToPeerID', self.coder)
        self.assertNotIn('ToPeerID', self.coder_h)
        self.assertIn('m_usToPeerID', self.freestyle)  # receive-side value exists

    def test_udp_shuffle_disabled(self):
        idx = self.coder.index('pBuffer[0] = pBuffer[5];')
        self.assertGreater(self.coder.rfind('/*', 0, idx),
                           self.coder.rfind('*/', 0, idx), 'shuffle in comment')

    def test_key_derivation_chain(self):
        for needle in ('m_KeySrc0 = 28109', 'm_KeySrc1 = 17459',
                       '0xaaaaaaaa', 'm_KeySrc0 ^ m_KeySrc1'):
            self.assertIn(needle, self.coder_h, needle)


class TcpCrossTest(TestCase):
    """Recovered Composer vs the live TCP 8-byte frame (mirror round-trip) —
    see docs/missing-structures.md「與 TCP 8-byte 框對質」."""

    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[2]
        old = root / 'old_sourcefile'
        cls.coder = (old / 'CTCPPacketCoder.cpp').read_text(
            encoding='utf-8', errors='replace')
        cls.coder_h = (old / 'CTCPPacketCoder.h').read_text(
            encoding='utf-8', errors='replace')
        cls.tcp = (old / 'CTCPClient.cpp').read_text(
            encoding='utf-8', errors='replace')
        cls.udp = (old / 'CUDPClient.cpp').read_text(
            encoding='utf-8', errors='replace')

    def test_tcp_frame_three_fields(self):
        for needle in ('pBuffer[7]', 'pBuffer[4]', 'pBuffer[3]', 'pBuffer[2]',
                       'pBuffer[5]', 'pBuffer[6]', 'usPacketLength', 'usCommand',
                       'ulSequenceNumber'):
            self.assertIn(needle, self.coder, needle)

    def test_gentag_matches_model(self):
        self.assertIn('tag = cs_key ^ (++s_tag)', self.coder_h)
        self.assertIn('++c_tag == (Tag ^ cs_key)', self.coder_h)

    def test_tcp_send_frame_layout(self):
        self.assertIn('sizeof(UINT)+sizeof(short)*2+sBufLen', self.tcp)
        self.assertIn('memcpy(pSndBuf+sizeof(UINT), &usPacketNum, sizeof(short))',
                      self.tcp)
        self.assertIn('m_PacketCoder.EncodePacket(pSndBuf, sLength)', self.tcp)

    def test_composer_two_paths(self):
        self.assertIn('CPacketComposer PacketComposer(0);', self.tcp)
        self.assertIn('PacketComposer.Finalize();', self.tcp)
        self.assertIn('GetPacketBuffer()', self.tcp)
        self.assertNotIn('PacketComposer', self.coder)  # composer is transport-side
        self.assertIn('m_DPMPacketComposer', self.udp)
        self.assertIn('CPacketComposer & PacketComposer', self.udp)


class KeyLifecycleTest(TestCase):
    """GenKey/GenClientKey formulas vs recovered Encryption.h values — see
    docs/missing-structures.md「金鑰生命週期對質」."""

    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[2]
        old = root / 'old_sourcefile'
        cls.coder_h = (old / 'CTCPPacketCoder.h').read_text(
            encoding='utf-8', errors='replace')
        cls.coder = (old / 'CTCPPacketCoder.cpp').read_text(
            encoding='utf-8', errors='replace')
        cls.wire = (Path(__file__).resolve().parent
                    / 'packet_wire.py').read_text(encoding='utf-8', errors='replace')

    def test_genclientkey_formula_matches(self):
        for needle in ('cs_key = c_key ^ s_key', 'c_tag = cs_key ^ 0xaaaaaaaa',
                       's_tag = cs_key ^ 0x55555555', 'c_tag >> c_shift1',
                       's_tag << s_shift4', 's_key >> s_shift5'):
            self.assertIn(needle, self.coder_h, needle)

    def test_recovered_shift_values(self):
        self.assertIn('c1 = (c_tag0 >> 5) & U8', self.wire)
        self.assertIn('c2 = (c_tag0 >> 9) & U16', self.wire)
        self.assertIn('c3 = (c_tag0 >> 17) & U8', self.wire)
        self.assertIn('c_tag0 << 11) | (self.c_key >> 21)', self.wire)
        self.assertIn('s1 = (s_tag0 >> 3) & U8', self.wire)
        self.assertIn('s2 = (s_tag0 >> 7) & U16', self.wire)
        self.assertIn('s3 = (s_tag0 >> 2) & U8', self.wire)
        self.assertIn('s_tag0 << 27) | (self.s_key >> 5)', self.wire)

    def test_tag_counter_init(self):
        self.assertIn('s_tag = cs_key & 0xfff;', self.coder_h)
        self.assertIn('c_tag = s_tag ^ 0xccc;', self.coder_h)
        self.assertIn('c_init = ((self.cs_key & 0xFFF) ^ 0xCCC)', self.wire)
        self.assertIn('s_init = self.cs_key & 0xFFF', self.wire)

    def test_incs_evolution(self):
        self.assertIn('c_inc = [5, 1, 9, 1023]', self.wire)
        self.assertIn('s_inc = [31, 12, 3, 11]', self.wire)
        self.assertIn('c1_key = (BYTE) (c1_key + c1_inc++)', self.coder)
        self.assertIn('s1_key = (BYTE) (s1_key + s1_inc++)', self.coder)


class Mechanism6896Test(TestCase):
    """6896 per-guest block mechanics (gender fallback + type-2 double write) —
    see docs/peer.md §13「6896 逐客塊機制」."""

    @classmethod
    def setUpClass(cls):
        cls.lines = source()
        cls.mech = '\n'.join(cls.lines[931438:931582])   # sub_B0E380 core

    def test_guest_block_wire_widths(self):
        window = self.mech
        self.assertIn('v40 = *(_WORD *)Src;', window)     # 2 B count
        self.assertIn('v36 = *(_BYTE *)Src;', window)     # 1 B type
        self.assertIn('Src = (char *)Src + 2;', window)
        self.assertIn('Src = (char *)Src + 1;', window)

    def test_gender_fallback_corrections(self):
        window = self.mech
        self.assertIn('if ( v35 == 1 && v29 == -1 )', window)
        self.assertIn('++v28;', window)
        self.assertIn('v36 == 1 && v41 == -1', window)
        self.assertIn('v36 == 2 && v38 == (void *)-1', window)
        self.assertIn('v39 += 3;', window)

    def test_type2_double_write(self):
        window = '\n'.join(self.lines[931546:931580])
        self.assertIn('if ( v36 == 2 )', window)
        self.assertIn('sub_549350()', window)
        self.assertIn('sub_436AD0(', window)

    def test_name_list_order_and_consume(self):
        window = self.mech
        self.assertIn('v18 = *((size_t **)v14 + 169);', window)
        self.assertIn('sub_726170((void ***)v14 + 169);', window)


class SeriesFlagTest(TestCase):
    """6030 same-series team flag (+32/+36) — see docs/peer.md
    §14「6030 同系列隊旗機制」."""

    @classmethod
    def setUpClass(cls):
        cls.lines = source()

    def test_face_series_table(self):
        window = '\n'.join(self.lines[282362:282445])  # sub_582490
        self.assertIn('case 24:', window)          # face 24-26 -> series 5
        self.assertIn('case 86:', window)          # face 86-90 -> series 2
        self.assertIn('case 91:', window)          # face 91-95 -> series 1
        self.assertIn('case 131:', window)         # face 131-139 -> series 8
        self.assertIn('default:', window)          # unknown -> 0

    def test_two_group_collection(self):
        window = '\n'.join(self.lines[467404:467425])  # sub_70FC30 item loop
        self.assertIn('sub_582490(*((_DWORD *)v43 + 7))', window)  # iFace
        self.assertIn('sub_554580(&v54, &v41);', window)  # slot-1 group
        self.assertIn('sub_554580(&v48, &v42);', window)  # slot-0 group
        self.assertIn('*((_DWORD *)v43 + 4) == 1', window)  # slot filter
        self.assertIn('355) < 1', window)                  # w710 filter

    def test_flag_semantics(self):
        window = '\n'.join(self.lines[467515:467556])  # sub_70FC30 tail
        self.assertIn('sub_549350() + 40) = v52;', window)
        self.assertIn('sub_549350() + 44) = v62;', window)
        self.assertIn('sub_549350() + 32) = 1;', window)
        self.assertIn('sub_549350() + 36) = 1;', window)

    def test_second_implementation(self):
        window = '\n'.join(self.lines[580460:580612])  # sub_816B00 (Room layer)
        self.assertIn('sub_582490(*((_DWORD *)v39 + 7))', window)
        self.assertIn('sub_554580(&v50, &v37);', window)
        self.assertIn('sub_554580(&v44, &v38);', window)
        self.assertIn('sub_549350() + 32) = 1;', window)


class ScratchClosureTest(TestCase):
    """R20 closures: sub_5A5F90 entry reset + 8070 widget op — see
    docs/missing-structures.md「收官：Packet 主攻殘餘缺口盤點」."""

    @classmethod
    def setUpClass(cls):
        cls.lines = source()

    def test_entry_reset_matches_parse(self):
        reset = '\n'.join(self.lines[300619:300640])
        self.assertIn('memset(this + 1, 0, 0x21u);', reset)   # 33 B field
        self.assertIn('memset((char *)this + 37, 0, 0x11u);', reset)  # 17 B
        parse = '\n'.join(self.lines[464867:464885])          # sub_709E00 case 1/2
        self.assertIn('memcpy(&v109[1], Src, 0x21u);', parse)  # same widths
        self.assertIn('Src, 0x11u);', parse)

    def test_8070_widget_op(self):
        window = '\n'.join(self.lines[931290:931306])         # sub_B0DE60
        self.assertIn('+ 160))(v12, 2, v11, 0);', window)     # widget op mode 2
        self.assertIn('_BYTE v11[8192]', '\n'.join(self.lines[931252:931268]))


class FieldNamingTest(TestCase):
    """Usage-based naming of the six unnamed 6017 fields + fourth copy — see
    docs/peer.md §15「6017 六無名欄用途反推」."""

    @classmethod
    def setUpClass(cls):
        cls.lines = source()
        cls.blob = '\n'.join(cls.lines)

    def test_title_icon_number(self):
        window = '\n'.join(self.lines[566045:566055])
        self.assertIn('sprite_title_icon', window)
        self.assertIn('*((_DWORD *)v174 + 231))', window)
        self.assertIn('"s1%d.png"', self.blob)   # sub_5FDE70 sprite family

    def test_pose_frames(self):
        self.assertIn('sub_C407F0(v176, *((_DWORD *)v174 + 230))',
                      '\n'.join(self.lines[566020:566030]))
        self.assertIn('sub_C407F0(v46[77], *((_DWORD *)j + 244))',
                      '\n'.join(self.lines[511460:511468]))

    def test_ui_flag_176(self):
        self.assertIn('*((_DWORD *)m + 176) == 1', '\n'.join(self.lines[579910:579914]))
        window = '\n'.join(self.lines[582848:582865])
        self.assertIn('+ 1852) == 0', window)
        self.assertIn('button_icon_gomain', window)

    def test_effect_code_pair(self):
        self.assertIn('sub_8F5E60((int)v26, (int)v27)',
                      '\n'.join(self.lines[579500:579508]))
        self.assertIn('v3 = 52110002;', self.blob)  # resource family

    def test_fourth_copy(self):
        window = '\n'.join(self.lines[747837:747855])
        self.assertIn('*((_DWORD *)v23 + 184) = v27;', window)  # case 2 chief
        copy = '\n'.join(self.lines[301619:301633])
        self.assertIn('+ 230) = *((_DWORD *)a2 + 230)', copy)
        self.assertIn('+ 244) = *((_DWORD *)a2 + 244)', copy)


class EffectChainTest(TestCase):
    """248/249 → sub_8F5E60 → 5211 resource → dedup/load/push — see
    docs/peer.md §16「特效鏈閉環」."""

    @classmethod
    def setUpClass(cls):
        cls.lines = source()
        cls.blob = '\n'.join(cls.lines)

    def test_mapping_table(self):
        body = '\n'.join(self.lines[681042:681150])
        self.assertIn('v3 = 52110002;', body)      # code 1/12, type==1
        self.assertIn('v3 = 52110252;', body)      # code 17
        self.assertIn('v3 = 52110001;', body)      # type!=1 twin
        self.assertIn('return v3;', body)          # default → 0

    def test_chain_end(self):
        window = '\n'.join(self.lines[579505:579545])
        self.assertIn('sub_8F5E60((int)v26, (int)v27)', window)
        self.assertIn('v231[2] == v229', window)   # dedup on node[2]
        self.assertIn('sub_557630(v131, v227, v226)', window)  # load
        self.assertIn('sub_45C800(v128, v130[0], &v227)', window)  # push

    def test_gate_and_args(self):
        window = '\n'.join(self.lines[579495:579507])
        self.assertIn('v137 != 0', window)
        self.assertIn('m + 248', window)
        self.assertIn('m + 249', window)


class AnchorAuditTest(TestCase):
    """Historical line-anchor spot checks (integrity audit 2026-12-14) — every
    cited function-definition anchor must still land on its line in the
    decompiled source. Catches source drift and phantom citations alike."""

    @classmethod
    def setUpClass(cls):
        cls.lines = source()

    def _defline(self, lineno, needle):
        line = self.lines[lineno]  # source() pads index 0 so index == line number
        self.assertIn(needle, line)

    def test_r18_r20_anchors(self):
        self._defline(282362, 'sub_582490(int a1)')
        self._defline(300620, 'sub_5A5F90(_DWORD *this)')
        self._defline(464683, 'sub_709E00(int this')
        self._defline(931385, 'sub_B0E380(void *this')

    def test_r21_r22_anchors(self):
        self._defline(347481, 'sub_5FDE70(')
        self._defline(681042, 'sub_8F5E60(int a1, int a2)')
        self._defline(301550, 'sub_5A8180(')
        self._defline(1077841, 'sub_C407F0(')


class DispatchTableTest(TestCase):
    """Main-line message-dispatch layer tables — see
    docs/peer.md §17「主線消息分派全表」and docs/generated/dispatch-layers.tsv."""

    @classmethod
    def setUpClass(cls):
        cls.lines = source()
        root = Path(__file__).resolve().parents[2]
        cls.tsv = (root / 'docs' / 'generated' / 'dispatch-layers.tsv').read_text(
            encoding='utf-8').splitlines()
        import dispatch_table
        cls.gen = dispatch_table

    def test_generator_up_to_date(self):
        self.assertEqual(self.gen.build(), '\n'.join(self.tsv) + '\n')

    def test_core_routes(self):
        want = [
            ('CInterfaceLayer_Lobby', '4010', 'sub_B0CDE0'),
            ('CInterfaceLayer_Lobby', '6017', 'sub_B0BE80'),
            ('CInterfaceLayer_Lobby', '6030', 'sub_B0D6D0'),
            ('CInterfaceLayer_Lobby', '6835', 'sub_B0D500'),
            ('CInterfaceLayer_Lobby', '6896', 'sub_B0E380'),
            ('CInterfaceLayer_Lobby', '7301', 'sub_B0D220'),
            ('CInterfaceLayer_Lobby', '8070', 'sub_B0DE60'),
            ('CInterfaceLayer_Room', '6017', 'sub_813C60'),
            ('CInterfaceLayer_Room', '6030', 'sub_816B00'),
            ('CInterfaceLayer_VSLobby', '6017', 'sub_AA1BB0'),
            ('CInterfaceLayer_TournamentMatchList', '6017', 'sub_B0BE80'),
        ]
        for layer, code, handler in want:
            rows = [r for r in self.tsv[1:]
                    if r.split('\t')[:1] == [layer] and r.split('\t')[3] == code]
            self.assertTrue(rows, f'{layer}/{code} missing')
            self.assertIn(handler, rows[0])

    def test_vslogic_pump_rows(self):
        """R102: queue-pull pump sub_A60CD0 (VSLogic) — 221 routed codes."""
        pump = [r for r in self.tsv[1:] if r.startswith('VSLogic\t')]
        self.assertEqual(len(pump), 221)
        by = {r.split('\t')[3]: r.split('\t')[4] for r in pump}
        want = {
            '6017': 'delegate#62.vf172', '6025': 'delegate#62.vf172',
            '6026': 'delegate#62.vf172', '6030': 'delegate#62.vf172',
            '6047': 'delegate#62.vf172', '6132': 'delegate#62.vf172',
            '6039': 'sub_A6C560', '6077': 'sub_A65CA0',
            '6082': 'sub_A72F90', '6122': 'sub_A71A60',
            '6140': 'sub_A65D30', '6009': 'sub_A72440',
            '6007': 'sub_A6C920', '9101': 'sub_A65B80',
            '15008': 'sub_A6F3E0', '15021': 'sub_A701B0',
            '5002': 'sub_A68840', '15010': 'sub_A70070',
            '4014': 'delegate#62.vf172', '6300': 'delegate#62.vf172',
            '1024': 'sub_A71AC0',
        }
        for code, handler in want.items():
            self.assertEqual(by.get(code), handler, code)
        self.assertEqual(
            sum(1 for r in pump if r.split('\t')[4] == 'delegate#62.vf172'), 131)

    def test_vslogic_label_tails(self):
        """Shared-tail tokens grounded in the label bodies, verbatim."""
        self.assertEqual(self.lines[850333].strip(), 'LABEL_133:')
        tail = '\n'.join(self.lines[850333:850342])
        self.assertIn('(this + 12) + 44', tail)       # vf44(this+12)
        self.assertIn(')(v3, 62);', tail)             # vf44(62)
        self.assertIn('*(_DWORD *)v7 + 172', tail)    # vf172 delegate
        self.assertIn('(unsigned __int16)v8,', tail)  # code arg
        self.assertEqual(self.lines[850406].strip(), 'LABEL_96:')
        self.assertIn('sub_A70070', self.lines[850407])

    def test_vslogic_compare_arms_documented(self):
        """Compound/range compare arms stay doc-only (peer.md §17 table)."""
        root = Path(__file__).resolve().parents[2]
        peer = (root / 'docs' / 'peer.md').read_text(encoding='utf-8')
        for anchor in ('0x5DDu', '0xDBA', '0x2726', '0x3A9Du',
                       '== 12002', '!= 9445', '221 列'):
            self.assertIn(anchor, peer)
        pump = [r for r in self.tsv[1:] if r.startswith('VSLogic\t')]
        codes = {r.split('\t')[3] for r in pump}
        for doc_only in ('1032', '3012', '4006', '5061', '9445', '12002'):
            self.assertNotIn(doc_only, codes)

    def test_gamelogic_pump_rows(self):
        """R103: queue-pull pump sub_A28430 (GameLogic) — dual tree: v20
        then v13 (LABEL_59), REBASED switch tables self-validated by the
        handler's explicit code argument (case 182 -> sub_A2F3D0(..., 6381,
        ...) = 6199+182)."""
        pump = [r for r in self.tsv[1:] if r.startswith('GameLogic\t')]
        self.assertEqual(len(pump), 79)
        by = {r.split('\t')[3]: r.split('\t')[4] for r in pump}
        # v20 tree (rebase v20 -= 6199 @826031): case 0/23/182/184/191
        self.assertEqual(by['6199'], 'sub_A3DFC0')
        self.assertEqual(by['6222'], 'sub_5FBBC0')   # #5/#52/#60 by mode
        self.assertEqual(by['6381'], 'sub_A2F3D0')   # arm arg asserts 6381
        self.assertEqual(by['6383'], 'sub_A2F4D0')   # arm arg asserts 6383
        self.assertEqual(by['6390'], 'sub_A2F650')   # arm arg asserts 6390
        self.assertEqual(by['6036'], 'vf432')        # vf fallback
        self.assertEqual(by['3514'], 'fwd:sub_5ECE70(#5/#52/#60)')
        self.assertEqual(by['15010'], 'fwd:sub_5ECE70(#5/#52/#60)')
        self.assertEqual(by['1004'], 'sub_A37FD0')
        self.assertIn('v20 -= 6199;', self.lines[826031])
        self.assertIn('LABEL_53:', self.lines[826090])
        # v13 tree (LABEL_59): rebases 8204/7019/6017 — each group carries
        # at least one arm whose handler arg states the absolute code
        self.assertEqual(by['8280'], 'sub_A2C910')   # 8204+76 (arg 8280)
        self.assertEqual(by['8405'], 'sub_A2C910')   # 8204+201 (arg 8405)
        self.assertEqual(by['7063'], 'sub_A2D2A0')   # 7019+44 (arg 7063)
        self.assertEqual(by['7071'], 'sub_A2A940')   # 7019+52 (arg 7071)
        self.assertEqual(by['6059'], 'sub_A2FC10')   # 6017+42 (arg 6059)
        self.assertEqual(by['6084'], 'sub_A3D320')   # 6017+67 (arg 6084)
        self.assertEqual(by['6110'], 'sub_A2A7F0')   # 6017+93 (arg 6110)
        self.assertEqual(by['6017'], 'vf328')
        self.assertEqual(by['5002'], 'vf264')
        self.assertEqual(by['3008'], 'sub_A2D5E0')
        self.assertIn('v13 -= 8204;', self.lines[826202])
        self.assertIn('v13 -= 7019;', self.lines[826321])
        self.assertIn('v13 -= 6017;', self.lines[826379])
        # compound / range compare arms stay doc-only (peer.md §17)
        for doc_only in ('6758', '6760', '9450', '15005', '15006'):
            self.assertNotIn(doc_only, by)

    def test_common_push_rows(self):
        """R103: push-style dispatcher sub_5ECE70 (Common; ``__int16 *Src``
        buffer signature) — 50 switch cases + 11 == literals = 61 rows."""
        rows = [r for r in self.tsv[1:] if r.startswith('Common\t')]
        self.assertEqual(len(rows), 61)
        by = {r.split('\t')[3]: r.split('\t')[4] for r in rows}
        self.assertEqual(by['1503'], 'sub_602ED0')
        self.assertEqual(by['3514'], 'sub_5EDA10')
        self.assertEqual(by['15010'], 'sub_5F4970')
        self.assertEqual(by['1004'], 'sub_5F0CD0')
        self.assertEqual(by['8280'], 'sub_5EE800')
        self.assertEqual(by['8805'], '')   # (*this)[36] virtual call
        self.assertEqual(by['8302'], '')   # unknown_libname_180
        self.assertEqual(by['6084'], '')   # (*this)[49] virtual call

    def test_hex_case_completeness(self):
        """R104: case labels are decimal OR hex (optional u suffix) — every
        label of every tracked dispatcher body must surface as a row.
        The decimal-only CASE_RE had silently dropped 74 rows (Channel 41,
        Item 19, IDCheck 7, Login 7)."""
        import re

        import dispatch_table as dt
        lines = self.lines
        found = dt.discover(lines) + [
            (l, fn, st, v, b) for _k, l, fn, st, v, b, _lab in dt.EXTRA]
        rows_by = {}
        for r in self.tsv[1:]:
            f = r.split('\t')
            rows_by.setdefault(f[1], []).append((int(f[2]), f[3], f[4]))
        case_re = re.compile(r'case (0x[0-9A-Fa-f]+u?|\d+u?):')
        for cls, fn, start, subject, buf in found:
            s0, e = dt.body_range(lines, start)
            want = [(i, str(int(m.group(1).rstrip('u'), 0)))
                    for i in range(s0, e)
                    for m in [case_re.search(lines[i])] if m]
            have = [(ln, code) for ln, code, _h in rows_by.get(fn, [])]
            # rebase switch tables add a fixed offset to the label
            # (self-validated per group in test_gamelogic_pump_rows);
            # completeness here guards against SILENT drops: every label
            # line must carry a row with the label (+ a known rebase).
            rebases = (0, 6199, 8204, 7019, 6017)
            for ln, code in want:
                label = int(code)
                want_codes = {str(label + k) for k in rebases}
                got = {c for l, c in have if l == ln}
                self.assertTrue(got & want_codes,
                                f'{fn}: case@{ln} label {code} dropped')
        # gameid duplication pair (FSLoginCommon.h:82-86) surfaced:
        idcheck = {code: handler for _ln, code, handler in rows_by['sub_6AD9F0']}
        self.assertEqual(idcheck['8103'], 'sub_6AED50')
        self.assertEqual(idcheck['8105'], 'sub_6AF160')
        self.assertEqual(idcheck['10011'], 'sub_6AF440')
        # Channel/Login hex cases decoded: 0x3EC=1004, 0x4E21=20001
        chan = {code: handler for _ln, code, handler in rows_by['sub_617160']}
        self.assertEqual(chan['1004'], 'sub_620DF0')
        login = {code: handler for _ln, code, handler in rows_by['sub_72AE20']}
        self.assertEqual(login['20001'], 'sub_72C230')
        # sentinel/flag tests must NOT leak as codes (ENTRY_RE lookbehind)
        allcodes = {f[3] for f in (r.split('\t') for r in self.tsv[1:])}
        self.assertNotIn('0', allcodes)
        self.assertNotIn('32768', allcodes)
        self.assertNotIn('65535', allcodes)
        # pure forwarders stay row-free (documented in peer.md §17)
        self.assertNotIn('sub_6119D0', rows_by)   # AllUserPaper -> sub_5EB290
        self.assertNotIn('sub_ADC410', rows_by)   # Mission -> shared core

    def test_line_anchors(self):
        rows = {r.split('\t')[3]: r.split('\t')[2] for r in self.tsv[1:]
                if r.startswith('CInterfaceLayer_Room\t')}
        self.assertEqual(rows['6017'], '576717')
        self.assertIn('else if ( a2 == 6017 )', self.lines[576717])
        self.assertIn('case 4010:', self.lines[454317])

    def test_gameplay_subcode(self):
        rows = [r for r in self.tsv[1:] if r.startswith('CLogicLayer_GamePlayGround')]
        codes = [r.split('\t')[3] for r in rows]
        self.assertEqual(codes, ['1', '2', '3'])
        self.assertIn('switch ( v26 )', '\n'.join(self.lines[747718:747724]))


class TcpClientStateTest(TestCase):
    """CTCPClient connection state machine — see
    docs/peer.md §18「TCP/UDP Client 狀態機」."""

    @classmethod
    def setUpClass(cls):
        cls.lines = source()

    def test_state_lifecycle(self):
        window = '\n'.join(self.lines[1108470:1108489])
        self.assertIn('*(_DWORD *)(this + 4) = 0;', window)   # state → 0
        self.assertIn('sub_C79040(*(SOCKET **)(this + 8), 2);', window)  # shutdown
        self.assertIn('sub_C79070(*(SOCKET **)(this + 8));', window)     # closesocket
        self.assertIn('sub_C72E70((_DWORD *)this, 5);', window)          # event 5
        self.assertIn('*(_DWORD *)(this + 4) = 1;', self.lines[1108442])  # state → 1

    def test_connect_pump(self):
        window = '\n'.join(self.lines[1108421:1108469])
        self.assertIn('sub_C79200(*(SOCKET **)(this + 8), cp, a3)', window)  # WSAConnect
        self.assertIn('sub_C72AF0(this, 10, 0, nullptr, nullptr)', window)   # hello
        self.assertIn('CTCPClient::ProcessCoderPacket(this, v10, v8, (int)v9)',
                      window)

    def test_control_frame_18b(self):
        window = '\n'.join(self.lines[1108489:1108532])
        self.assertIn('v8 = (char *)operator new[](0x12u);', window)
        self.assertIn('*((_WORD *)v8 + 3) = 10;', window)
        self.assertIn('sub_C78BA0(this + 32860, v8, v12);', window)

    def test_dual_client(self):
        window = '\n'.join(self.lines[1105474:1105511])
        self.assertIn('dword_11FAA60 = (int)v1;', window)
        self.assertIn('sub_C71E90(dword_11FAA60)', window)
        self.assertIn('dword_11FAA60 != 0', '\n'.join(self.lines[1105511:1105520]))
        self.assertIn('dword_11FAA68', '\n'.join(self.lines[1105610:1105625]))

    def test_socket_init(self):
        window = '\n'.join(self.lines[1108182:1108207])
        self.assertIn('CWSASocket::possible_ctor_or_dtor(v4)', window)
        self.assertIn('memset((void *)(this + 30), 0, 0x8000u);', window)
        self.assertIn('*(_WORD *)(this + 32800) = 0;', window)


class DesignPackTest(TestCase):
    """Design-pack overview integrity — see
    docs/server-design.md §8「設計包總覽」."""

    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[2]
        cls.doc = (root / 'docs' / 'server-design.md').read_text(encoding='utf-8')
        cls.root = root

    def test_index_files_exist(self):
        for rel in (
            'docs/generated/dispatch-layers.tsv',
            'docs/generated/primary-send.md',
            'docs/generated/primary-receive.md',
            'docs/generated/receive-gaps.md',
            'docs/generated/opcodes.md',
            'docs/generated/secondary.md',
            'tools/audit/packet_wire.py',
            'tools/audit/packet_def.py',
            'docs/tcp.md', 'docs/flows.md', 'docs/packet.md',
            'docs/missing-structures.md', 'docs/peer.md',
        ):
            self.assertTrue((self.root / rel).exists(), rel)

    def test_red_lines_and_order(self):
        section = self.doc.split('## 8. 設計包總覽', 1)[1]
        self.assertEqual(section.count('1. `PACKET_TYPE_*`'), 1)
        self.assertIn('6. P2P 層（FSP2PNetRaknet）', section)
        self.assertIn('### 8.1 實作順序', section)
        self.assertIn('sub_C72710', section)  # end-to-end flow anchors
        self.assertIn('dispatch-layers.tsv', section)


class FlowInstanceTest(TestCase):
    """End-to-end flow instances — see docs/flows.md §7「連線握手與房客名冊」."""

    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[2]
        cls.doc = (root / 'docs' / 'flows.md').read_text(encoding='utf-8')

    def test_chain_narrative(self):
        section = self.doc.split('## 7. 端到端實例', 1)[1]
        for needle in (
            'sub_C72710', 'ProcessCoderPacket', 'sub_C728F0',
            'sub_B0BE80', 'sub_813C60', 'sub_AA1BB0',
            '146+4n', 'sub_8F5E60', '5211xxxx',
            '五層各自成立',
        ):
            self.assertIn(needle, section)

    def test_section6_gate_preserved(self):
        head = self.doc.split('## 7. 端到端實例', 1)[0]
        self.assertIn('靜態證據進展（Packet 主攻後）', head)
        self.assertIn('時序、剩餘長度與實際順序仍待樣本', head)
        self.assertIn('不依相鄰 ID 配對、不補預設回應', head)


class ChatFamilyTest(TestCase):
    """5002 chat-message family (17-layer twins) — see
    docs/peer.md §19「5002 聊天訊息族」."""

    @classmethod
    def setUpClass(cls):
        cls.lines = source()
        cls.blob = '\n'.join(cls.lines)

    def test_parse_block(self):
        window = '\n'.join(self.lines[465732:465748])
        self.assertIn('v60 = *a2;', window)
        self.assertIn('if ( v60 == 5 )', window)
        self.assertIn('memcpy(Source, Src, 0xFu);', window)
        self.assertIn('strcpy(Destination, (const char *)Src);', window)
        self.assertIn('strlen(Destination) + 1', window)

    def test_twin_crosscheck(self):
        window = '\n'.join(self.lines[581745:581762])
        self.assertIn('v105 = *((_BYTE *)a2 + 4);', window)
        self.assertIn('if ( v91 == 5 )', window)
        self.assertIn('memcpy(Str2, Src, 0xFu);', window)
        self.assertIn('strlen(Destination) + 1', window)

    def test_ui_targets(self):
        for name in ('button_chat_tab_lobby', 'sprite_message_alarm_lobby',
                     'sprite_message_alarm_club',
                     'sprite_message_alarm_groupbattle'):
            self.assertIn(name, self.blob)

    def test_twin_count(self):
        root = Path(__file__).resolve().parents[2]
        tsv = (root / 'docs' / 'generated' / 'dispatch-layers.tsv').read_text(
            encoding='utf-8')
        rows = [r for r in tsv.splitlines()[1:] if r.split('\t')[3] == '5002']
        self.assertEqual(len(rows), 20)  # +VSLogic/GameLogic pumps +Item hex (R104)
        self.assertIn('sub_70C350', tsv)
        self.assertIn('sub_819DD0', tsv)


class KeyScheduleSourceTest(TestCase):
    """Machine cross-check: every hard-coded key-schedule constant in
    packet_wire.py against the CTCPPacketCoder::InitializeInstance constant
    table (L1108706) and the GenKey bodies (sub_C73420/sub_C73480) in the
    decompiled source. Transcription drift becomes impossible."""

    @classmethod
    def setUpClass(cls):
        cls.lines = source()
        import re
        table = {}
        for line in cls.lines[1108707:1108795]:
            m = re.search(r'\*\(_(?:DWORD|BYTE|WORD) \*\)\(this \+ (\d+)\) = (-?\d+);', line)
            if m:
                table[int(m.group(1))] = int(m.group(2)) & 0xFFFFFFFF
        cls.table = table

    def test_named_constants(self):
        self.assertEqual(self.table[152], pw.S1)        # 1942215
        self.assertEqual(self.table[164], pw.S3N)       # 25
        self.assertEqual(self.table[176], pw.S4N)       # 7

    def test_c_stream_shifts(self):
        # c1 = c_tag0 >> 5, c2 >> 9, c3 >> 17, c4 = (c_tag0 << 11) | (c_key >> 21)
        self.assertEqual(self.table[292], 5)
        self.assertEqual(self.table[296], 9)
        self.assertEqual(self.table[300], 17)
        self.assertEqual(self.table[308], 11)
        self.assertEqual(self.table[312], 21)

    def test_s_stream_shifts(self):
        # s1 = s_tag0 >> 3, s2 >> 7, s3 >> 2, s4 = (s_tag0 << 27) | (s_key >> 5)
        self.assertEqual(self.table[344], 3)
        self.assertEqual(self.table[352], 7)
        self.assertEqual(self.table[356], 2)
        self.assertEqual(self.table[364], 27)
        self.assertEqual(self.table[368], 5)

    def test_genkey_bodies(self):
        s_body = '\n'.join(self.lines[1108795:1108810])
        self.assertIn('*(this + 6) = *(this + 38) ^ *(this + 15);', s_body)   # S1 ^ s_key
        self.assertIn('>> *(this + 44)', s_body)                              # S4N=7
        self.assertIn('<< *(this + 41)', s_body)                              # S3N=25
        c_body = '\n'.join(self.lines[1108807:1108835])
        self.assertIn('0xAAAAAAAA', c_body)      # c_tag0 seed
        self.assertIn('0x55555555', c_body)      # s_tag0 seed
        self.assertIn('& 0xFFF', c_body)         # s_init
        self.assertIn('^ 0xCCC', c_body)         # c_init
        # counter increments live in the coder table
        self.assertEqual(self.table[264], 1023)  # c_inc[3]
        self.assertEqual(self.table[268], 31)    # s_inc[0]
        self.assertEqual(self.table[270], 12)    # s_inc[1]
        self.assertEqual(self.table[276], 3)     # s_inc[2]
        self.assertEqual(self.table[280], 11)    # s_inc[3]


class ResidualClaimsTest(TestCase):
    """Residual-claim re-verification (2026-12-14 sweep): negative results are
    pinned as regressions so source drift or a missed write cannot slip past.
    Covers docs/missing-structures.md「殘餘缺口」item 3."""

    @classmethod
    def setUpClass(cls):
        cls.lines = source()
        cls.blob = '\n'.join(cls.lines)
        root = Path(__file__).resolve().parents[2]
        cls.root = root

    def test_4760_zero_writes(self):
        self.assertNotIn('+ 4760) = ', self.blob)     # dword form
        self.assertNotIn('+ 19040) = ', self.blob)    # byte form
        self.assertNotIn('+ 9520) = ', self.blob)     # word form
        self.assertNotIn('+ 0x4A60) = ', self.blob)   # hex form

    def test_lurker_single_domain(self):
        for i, line in enumerate(self.lines):
            if 'dword_11FAA64' in line:
                if 'guessed type' in line or 'weak' in line:
                    continue
                if i == 77400:  # the declaration itself
                    continue
                self.assertGreaterEqual(i, 1105453, line)
                self.assertLessEqual(i, 1105765, line)

    def test_packetnum_alias_settled(self):
        client = (self.root / 'old_sourcefile' / 'CTCPClient.cpp').read_text(
            encoding='utf-8', errors='replace')
        fs = (self.root / 'old_sourcefile' / 'FreeStyle.h').read_text(
            encoding='utf-8', errors='replace')
        self.assertIn('usPacketNum  = *((unsigned short*) (&m_TCPReadBuffer[4]))', client)
        self.assertIn('m_usPacketNum;// Offset=0x400e', fs)
        self.assertIn('CTCPClient::ProcessCoderPacket(int this, __int16 usPacketNum',
                      self.blob)

    def test_173_copy_only_anchor(self):
        self.assertIn('+ 173) = *((_DWORD *)a2 + 173)', self.lines[301593])

    def test_empty_body_inventory(self):
        gaps = (self.root / 'docs' / 'generated' / 'receive-gaps.md').read_text(
            encoding='utf-8')
        self.assertIn('空實作=2', gaps.splitlines()[5])

    def test_initialize_settled(self):
        body = '\n'.join(self.lines[1106200:1106212])
        self.assertIn('*(_WORD *)(this + 5) = a2;', body)     # packet-num write
        self.assertIn('*(_WORD *)(this + 16388) = 5;', body)  # cursor = header size
        calls = '\n'.join(self.lines[747205:747235])
        self.assertIn('CPacketComposer::possible_ctor_or_dtor_0(v4, 6620)', calls)


class EncodeSourceTest(TestCase):
    """Encode/decode operation sequence machine cross-check against the
    authoritative sources: old_sourcefile/CTCPPacketCoder.h (GenClientKey/
    GenTag inlines) and CTCPPacketCoder.cpp (EncodePacket/DecodePacket).
    Includes an independent execution of the source-parsed shuffle against
    packet_wire.encode_s output."""

    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[2]
        cls.h = (root / 'old_sourcefile' / 'CTCPPacketCoder.h').read_text(
            encoding='utf-8', errors='replace')
        cls.cpp = (root / 'old_sourcefile' / 'CTCPPacketCoder.cpp').read_text(
            encoding='utf-8', errors='replace')

    def test_genclientkey_lines(self):
        for needle in (
            'cs_key = c_key ^ s_key;',
            'c_tag = cs_key ^ 0xaaaaaaaa;',
            's_tag = cs_key ^ 0x55555555;',
            'c4_key = (unsigned long) (c_tag << c_shift4) | (c_key >> c_shift5);',
            's4_key = (unsigned long) (s_tag << s_shift4) | (s_key >> s_shift5);',
            's_tag = cs_key & 0xfff;',
            'c_tag = s_tag ^ 0xccc;',
        ):
            self.assertIn(needle, self.h)

    def test_gentag_line(self):
        self.assertIn('tag = cs_key ^ (++s_tag);', self.h)

    def test_encodepacket_ops(self):
        for needle in (
            '*((unsigned short*) (pBuffer + 4)) ^= s2_key;',
            '*((unsigned short*) (pBuffer + 6)) ^= s2_key;',
            'pBuffer[0] = pBuffer[5];',
            'pBuffer[2] = pBuffer[6];',
            'pBuffer[6] = pBuffer[4];',
            'pBuffer[4] = pBuffer[7];',
            'pBuffer[1] = ((unsigned char *) &tag)[2];',
            'pBuffer[3] = ((unsigned char *) &tag)[0];',
            'pBuffer[5] = ((unsigned char *) &tag)[3];',
            'pBuffer[7] = ((unsigned char *) &tag)[1];',
            's1_key = (BYTE) (s1_key + s1_inc++);',
            's4_key += s4_inc++;',
        ):
            self.assertIn(needle, self.cpp)

    def test_decodepacket_reads(self):
        for needle in (
            '((unsigned char *) (&usPacketLength))[0] = pBuffer[7];',
            '((unsigned char *) (&usPacketLength))[1] = pBuffer[4];',
            'usPacketLength ^= c2_key;',
            '((unsigned char *) &ulSequenceNumber)[0] = pBuffer[0];',
            '((unsigned char *) &ulSequenceNumber)[3] = pBuffer[5];',
            '((unsigned char *) &usCommand)[0] = pBuffer[1];',
            '((unsigned char *) &usCommand)[1] = pBuffer[6];',
            'c4_key += c4_inc++;',
        ):
            self.assertIn(needle, self.cpp)

    def test_source_derived_execution(self):
        """Parse EncodePacket's shuffle lines and execute them independently;
        the result must equal packet_wire.encode_s output byte-for-byte."""
        import re
        body_src = self.cpp.split('void CTCPPacketCoder::EncodePacket', 1)[1]
        ops = []
        for m in re.finditer(r'pBuffer\[(\d)\] = pBuffer\[(\d)\];', body_src):
            ops.append(('copy', int(m.group(1)), int(m.group(2))))
        for m in re.finditer(
                r'pBuffer\[(\d)\] = \(\(unsigned char \*\) &tag\)\[(\d)\];', body_src):
            ops.append(('tag', int(m.group(1)), int(m.group(2))))
        self.assertEqual(ops, [
            ('copy', 0, 5), ('copy', 2, 6), ('copy', 6, 4), ('copy', 4, 7),
            ('tag', 1, 2), ('tag', 3, 0), ('tag', 5, 3), ('tag', 7, 1),
        ])

        w = wire()          # fresh codec; first encode_s is deterministic
        s2 = w.s2
        tag = ((w.s_init + 1) ^ w.cs_key) & 0xFFFFFFFF
        t = struct.pack('<I', tag)
        cmd, body = 2001, b'\x01\x02\x03'
        frame = bytearray(8 + len(body))
        struct.pack_into('<HH', frame, 4, cmd ^ s2, len(body) ^ s2)
        frame[8:] = body
        ref = bytearray(8 + len(body))
        for kind, dst, srcp in ops:
            ref[dst] = frame[srcp] if kind == 'copy' else t[srcp]
        # body XOR per EncodePacket tail rules (s1..s4 = pre-evolution keys)
        buf = bytearray(body)
        k1, k2, k3, k4 = w.s1, w.s2, w.s3, w.s4
        i, n = 0, len(buf)
        while n - i >= 8:
            struct.pack_into('<II', buf, i,
                             struct.unpack_from('<I', buf, i)[0] ^ k4,
                             struct.unpack_from('<I', buf, i + 4)[0] ^ k4)
            i += 8
        if n - i >= 4:
            struct.pack_into('<I', buf, i, struct.unpack_from('<I', buf, i)[0] ^ k4)
            i += 4
        rem = n - i
        if rem == 3:
            struct.pack_into('<H', buf, i, struct.unpack_from('<H', buf, i)[0] ^ k2)
            buf[i + 2] ^= k3
        elif rem == 2:
            struct.pack_into('<H', buf, i, struct.unpack_from('<H', buf, i)[0] ^ k2)
        elif rem == 1:
            buf[i] ^= k1
        ref[8:] = buf
        self.assertEqual(bytes(ref), w.encode_s(cmd, body))


class ClubFamilyTest(TestCase):
    """9301/9303/7112 Club-report families and the 5FDxxx send cluster (R31)."""

    @classmethod
    def setUpClass(cls):
        cls.src = source()

    def test_9301_sub_dispatch_and_9302_reply(self):
        win = '\n'.join(self.src[347007:347190])
        self.assertIn('v29 = *a2;', win)
        self.assertIn('switch ( v29 )', win)
        self.assertIn('"T_MSG_SWEARREPORT_03"', win)
        self.assertIn('memcpy(v22, Buffer, 0xFu);', win)          # 15B name
        self.assertIn('*(_DWORD *)&v22[15] = Src;', win)          # 4B length
        self.assertIn('memcpy(v23, v21, Src + 1);', win)          # variable body
        self.assertIn('sub_C6E600(9302, (_BYTE *)v16 - v22, v22);', win)

    def test_9303_prompts_and_6750_sender(self):
        win = '\n'.join(self.src[347190:347330])
        self.assertIn('switch ( v27 )', win)
        for tag in ('"T_MSG_SWEARREPORT_02"', '"T_MSG_SWEARREPORT_03"',
                    '"T_MSG_SWEARREPORT_05"', '"T_MSG_SWEARREPORT_13"',
                    '"T_MSG_SWEARREPORT_14"', '"T_MSG_SWEARREPORT_04"'):
            self.assertIn(tag, win)
        self.assertIn('sub_C6E600(6750, 0, v1);', win)            # sub_5FD4F0
        self.assertIn('sub_C6E650(32118, 6750, v3, v2);', win)

    def test_10002_array_loop_and_6752_send(self):
        win = '\n'.join(self.src[347330:347480])
        self.assertIn('for ( i = 0; i < v15; ++i )', win)         # v15 entries
        self.assertIn('*v14++ = v8;', win)                        # 5 dwords/entry
        self.assertIn('v16,\n           10002,', win)           # UI dispatch
        self.assertIn('sub_C6E600(6752, &v3 - v2, v2);', win)     # sub_5FD8A0

    def test_7112_unified_entry(self):
        win = '\n'.join(self.src[513081:513135])
        self.assertIn('v18 == 0', win)
        self.assertIn('31 * i + 2512', win)                        # 4x31B name slots
        self.assertIn('v15, 998,', win)                            # internal message

    def test_6752_6750_trigger_chain(self):
        head = '\n'.join(self.src[618820:618975])
        self.assertIn('case 6u:', head)                          # UI event dispatch
        send = '\n'.join(self.src[625310:625335])
        self.assertIn('sub_87BED0(this)', send)                  # this+270 branch
        self.assertIn('sub_5FD4F0();', send)                     # empty path
        b4b0 = '\n'.join(self.src[627209:627235])
        self.assertIn('sub_5FD8A0(this + 49);', b4b0)            # 15B name at +49
        self.assertIn('*(this + 48) == 7', b4b0)                 # mode tail
        self.assertIn('*(this + 48) == 8', b4b0)

    def test_6835_batch_delta_wire(self):
        win = '\n'.join(self.src[930999:931075])
        self.assertIn('v14 = *(_DWORD *)a1;', win)                # N count
        self.assertIn('for ( i = 0; i < v14; ++i )', win)
        self.assertIn('memcpy(Str2, Src, 0xFu);', win)            # 15B name
        self.assertIn('sub_5A8980(v4, Str2)', win)                # name lookup
        self.assertIn('if ( (int)j >= SLODWORD(v7) )', win)       # outer count
        self.assertIn('k < SLODWORD(v8)', win)                    # inner count
        self.assertIn('+ v11;', win)                              # accumulate delta


class OutboundTableTest(TestCase):
    """Outbound composer census generator consistency (R33)."""

    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[2]
        cls.tsv = (root / 'docs' / 'generated' / 'outbound-lanes.tsv').read_text(
            encoding='utf-8').splitlines()
        import outbound_table
        cls.gen = outbound_table

    def test_generator_up_to_date(self):
        self.assertEqual(self.gen.render(self.gen.rows()),
                         '\n'.join(self.tsv) + '\n')
        root = Path(__file__).resolve().parents[2]
        fills = (root / 'docs' / 'generated' / 'outbound-fills.tsv').read_text(
            encoding='utf-8')
        self.assertEqual(self.gen.fills(self.gen.rows()), fills)
        bodies = (root / 'docs' / 'generated' / 'outbound-bodies.tsv').read_text(
            encoding='utf-8')
        self.assertEqual(self.gen.bodies(fills), bodies)
        specd = {r.split('\t')[1] for r in bodies.splitlines()[1:]}
        self.assertGreaterEqual(len(specd), 130)   # codes with >=1 spec site
        # every compose site has a spec row (946): empty/len-formula complete
        self.assertEqual(len(bodies.splitlines()) - 1, 946)

    def test_census_shape(self):
        data = self.gen.rows()
        compose = [r for r in data if r[4] == 'compose']
        self.assertEqual(len(compose), 946)          # compose sites
        self.assertEqual(len(data), 1906)            # + reliable/forward/dynamic
        self.assertEqual(len([r for r in data if r[4] == 'forward']), 12)
        self.assertEqual(len([r for r in data if r[4] == 'dynamic']), 4)
        codes = {r[2] for r in compose}
        self.assertEqual(len(codes), 410)            # unique outbound codes
        for code in (2, 1003, 1023, 9302, 6750, 6752, 6020, 7302, 6895,
                     32117):
            self.assertIn(code, codes)
        self.assertNotIn(32118, codes)   # reliability seq arg, not a code
        zero = {r[2] for r in compose if r[3] == '0'}
        self.assertEqual(len(zero), 123)             # codes with empty sends
        pure = {c for c in codes
                if {r[3] for r in compose if r[2] == c} == {'0'}}
        self.assertEqual(len(pure), 116)             # empty-only codes


class PacketSemanticsTest(TestCase):
    """Packet semantics compilation: legacy names x wire evidence x text."""

    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[2]
        cls.gen_dir = root / 'docs' / 'generated'
        cls.tsv = (cls.gen_dir / 'packet-semantics.tsv').read_text(
            encoding='utf-8')
        cls.md = (cls.gen_dir / 'packet-semantics.md').read_text(
            encoding='utf-8')
        import packet_semantics
        cls.gen = packet_semantics

    def test_generator_up_to_date(self):
        tsv, md = self.gen.build()
        self.assertEqual(tsv, self.tsv)
        self.assertEqual(md, self.md)

    def test_header_names_locked(self):
        root = Path(__file__).resolve().parents[2]
        nexus = (root / 'old_sourcefile' / 'NexusCommon.h').read_text(
            encoding='utf-8', errors='replace')
        self.assertIn('C2S_REQ_USERCERT', nexus)
        self.assertIn('S2C_USERCERT_RESULT', nexus)
        self.assertIn('S2C_P2P_All_READY', nexus)
        game = (root / 'old_sourcefile' / 'FSGameCommon.h').read_text(
            encoding='utf-8', errors='replace')
        self.assertIn('S2C_TEAM_MEMBER_RES', game)
        self.assertIn('S2C_INITIALGAME_REQ', game)
        login = (root / 'old_sourcefile' / 'FSLoginCommon.h').read_text(
            encoding='utf-8', errors='replace')
        self.assertIn('C2S_FS_AVATAR_CREATE_REQ', login)

    def test_coverage_shape(self):
        rows = self.tsv.splitlines()
        self.assertEqual(len(rows) - 1, 1289)  # union IDs (+pumps R102-103, +hex sweep R104)
        named = sum(1 for r in rows[1:] if r.split('\t')[2] != '—')
        self.assertEqual(named, 489)               # legacy-named IDs
        multi = sum(1 for r in rows[1:] if ',' in r.split('\t')[2])
        self.assertEqual(multi, 64)                # alias groups
        fields = sum(1 for r in rows[1:] if r.split('\t')[4] != '—')
        self.assertEqual(fields, 100)              # header field comments
        purpose = sum(1 for r in rows[1:] if r.split('\t')[9] != '—')
        self.assertEqual(purpose, 1289)            # full purpose coverage
        blank = sum(1 for r in rows[1:] if r.split('\t')[11] == '—')
        self.assertEqual(blank, 0)                 # every ID has >=1 source

    def test_composing_class_tokens(self):
        rows = self.tsv.splitlines()
        by_id = {r.split('\t')[0]: r.split('\t')[9] for r in rows[1:]}
        self.assertIn('CLogicLayer_Host', by_id['4131'])
        self.assertIn('CInterfaceLayer_GroupBattleResult', by_id['5318'])
        self.assertIn('送層', by_id['6357'])
        self.assertIn('收域', by_id['3451'])        # opcodes scope fallback

    def test_family_notes_anchored(self):
        fam = self.gen.FAMILY_NOTES
        self.assertIn('聊天族', fam[5000][0])
        self.assertIn('S2C_TEAM_MEMBER_RES', fam[6000][1])
        self.assertIn('peer.md', fam[6800][1])
        self.assertIn('peer.md', fam[9300][1])
        self.assertIn('32101=C2S_UDP_DATA', fam[32100][1])
        self.assertIn('TOTournamentWholeList', fam[8600][1])


class PacketAssetTest(TestCase):
    """Packet x asset-catalog cross reference."""

    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[2]
        cls.md = (root / 'docs' / 'generated' / 'packet-asset.md').read_text(
            encoding='utf-8')
        import packet_asset
        cls.gen = packet_asset

    def test_generator_up_to_date(self):
        self.assertEqual(self.gen.build(), self.md)

    def test_strong_bindings_anchored(self):
        # double-confirmed: domain word also in the legacy name
        self.assertIn('6069', self.md)
        self.assertIn('C2S_ITEM_SELECT_REQ', self.md)
        self.assertIn('S2C_ITEM_SELECT_RES', self.md)
        self.assertIn('6450', self.md)
        self.assertIn('C2S_CLUB_CREATE_REQ', self.md)

    def test_asset_tokens_in_semantics(self):
        root = Path(__file__).resolve().parents[2]
        tsv = (root / 'docs' / 'generated'
               / 'packet-semantics.tsv').read_text(encoding='utf-8')
        rows = {r.split('\t')[0]: r.split('\t')[9]
                for r in tsv.splitlines()[1:]}
        self.assertIn('資產:ITEM', rows['6069'])
        asset = sum(1 for v in rows.values() if '資產:' in v)
        self.assertEqual(asset, 130)


class PacketLayoutAuditTest(TestCase):
    """Header field-layout x mechanical fill-spec cross audit."""

    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[2]
        cls.md = (root / 'docs' / 'generated'
                  / 'packet-layout-audit.md').read_text(encoding='utf-8')
        import packet_layout_audit
        cls.gen = packet_layout_audit

    def test_generator_up_to_date(self):
        self.assertEqual(self.gen.build(), self.md)

    def test_findings_anchored(self):
        # the 1003 field-order contradiction between two headers
        self.assertIn('1003 同碼異欄組', self.md)
        self.assertIn('NexusCommon.h:134=strUserID→strUkey', self.md)
        self.assertIn('PacketDef.h:172=strUkey→strUserID', self.md)
        # the _ID128 dual constants
        self.assertIn('MAX_LOGINID_LENGTH 雙定義', self.md)
        self.assertIn('14／128', self.md)

    def test_arbitration_anchored(self):
        self.assertIn('線體仲裁（R54 定案）', self.md)
        self.assertIn('NexusCommon 序勝、PacketDef 反序否證', self.md)
        self.assertIn('szUserID[15]→szUKey[33]', self.md)
        self.assertIn('5001 | 完整度分歧', self.md)
        self.assertIn('에러가 있을땐 생략', self.md)
        self.assertIn('RoomInfo 全段有無屬錄包紅線不定論', self.md)

    def test_constants_ambiguity(self):
        consts, amb = self.gen.constants()
        self.assertIn('MAX_LOGINID_LENGTH', amb)
        self.assertEqual(amb['MAX_LOGINID_LENGTH'], {14, 128})
        self.assertEqual(consts['MAX_UKEY_LENGTH'], 36)

    def test_decode_side_reads(self):
        self.assertIn('解碼側讀序（收方對質）', self.md)
        self.assertIn('尺素全對', self.md)
        self.assertIn('NUL 約定', self.md)
        dec = self.gen.handler_reads()
        # 73 codes after the R62 strict extraction (direction + operand
        # anchoring + qmemcpy exclusion — false positives eliminated)
        self.assertGreaterEqual(len(dec), 73)
        from collections import Counter
        sizes = Counter(dec[3012]['sub_70CD10'])
        self.assertEqual(sizes[15], 1)             # szUserID[15] read
        self.assertEqual(sizes[33], 1)             # szUKey[33] read (strict)


class GenParsersTest(TestCase):
    """TS body-decoder descriptor generator lock."""

    def test_parsers_ts_up_to_date(self):
        from pathlib import Path

        import gen_parsers
        root = Path(__file__).resolve().parents[2]
        out = root / 'server' / 'src' / 'generated' / 'parsers.ts'
        self.assertEqual(out.read_text(encoding='utf-8'), gen_parsers.build())

    def test_descriptor_shape(self):
        import gen_parsers
        ts = gen_parsers.build()
        self.assertIn("1003: 'C2S_REQ_USERCERT'", ts)   # main-line name wins
        self.assertIn("  1003: [", ts)
        self.assertIn("off: 70, len: 15", ts)            # szUserID[15]
        self.assertIn("off: 85, len: 33", ts)            # szUKey[33]


class AuthShapesTest(TestCase):
    """1003 auth-body assembly shapes (server/src/auth.ts must track)."""

    def test_dual_shapes_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        rows = {r.split('\t')[0]: r for r in (root / 'docs' / 'generated'
                / 'outbound-fills.tsv').read_text(
            encoding='utf-8').splitlines()[1:]}
        full = rows['407616'].split('\t', 4)[4]   # 135B assembly shape
        self.assertIn('memcpy(v13, Src, 0x29u)', full)          # GAMEKEY 41B
        self.assertIn('memcpy(&v13[66], (const void *)(v10 + 1), 0xFu)', full)
        self.assertIn('memcpy(&v13[81], (char *)Src + 111, 0x25u)', full)
        tail = rows['343255'].split('\t', 4)[4]   # 205B tail shape
        self.assertIn('*(_DWORD *)&v13[66] = *((_DWORD *)Src + 659)', tail)
        self.assertIn('memcpy(&v13[70], (const void *)(v10 + 1), 0xFu)', tail)
        self.assertIn('memcpy(&v13[85], (char *)Src + 41, 0x21u)', tail)

    def test_server_auth_ts_tracks_offsets(self):
        root = Path(__file__).resolve().parents[2]
        src = (root / 'server' / 'src' / 'auth.ts').read_text(encoding='utf-8')
        for anchor in ('70, 15', '85, 33', '66, 15', '81, 37', '0, 41'):
            self.assertIn(anchor, src)


class GenS2CTest(TestCase):
    """S→C read-sequence encoder generator lock."""

    def test_encoders_ts_up_to_date(self):
        from pathlib import Path

        import gen_s2c
        root = Path(__file__).resolve().parents[2]
        out = root / 'server' / 'src' / 'generated' / 'encoders.ts'
        self.assertEqual(out.read_text(encoding='utf-8'), gen_s2c.build())

    def test_read_sequences_verbatim(self):
        import gen_s2c
        ts = gen_s2c.build()
        self.assertIn('  3002: [', ts)
        self.assertIn('[4, 4, 4, 4, 33, 17', ts)   # room-list read order
        self.assertIn("3002: 'S2C_ROOM_INFO'", ts)


class RoomListFramingTest(TestCase):
    """3002 list framing (§8.6) anchors — server/src/roomlist.ts tracks."""

    def test_layout_audit_section_86_present(self):
        root = Path(__file__).resolve().parents[2]
        md = (root / 'docs' / 'generated' / 'packet-layout-audit.md'
              ).read_text(encoding='utf-8')
        self.assertIn('### 8.6 3002 列表框架全解', md)
        self.assertIn('L464881', md)               # count read
        self.assertIn('每項線讀恰 10B', md)         # entry size (R62 fix)

    def test_roomlist_ts_tracks_constants(self):
        root = Path(__file__).resolve().parents[2]
        src = (root / 'server' / 'src' / 'roomlist.ts').read_text(
            encoding='utf-8')
        # correction #9: one room row per frame, 99+10n, case arm at dw@4
        self.assertIn('99 + 10 * n', src)
        self.assertIn('case = 1', src)
        self.assertIn('ONE frame = ONE room row', src)

    def test_count_read_assignment_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        line = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()[464880]  # L464881
        self.assertIn('v109[15] = *(_DWORD *)Src', line)


class RoomFlowFramingTest(TestCase):
    """3006/3008 result-body map (§8.7) anchors — roomflow.ts tracks."""

    def test_section_87_present(self):
        root = Path(__file__).resolve().parents[2]
        md = (root / 'docs' / 'generated' / 'packet-layout-audit.md'
              ).read_text(encoding='utf-8')
        self.assertIn('### 8.7 3006/3008 房流結果體逐讀 map', md)
        self.assertIn('dw ErrorCode(v50)@12', md)   # 3008 ErrorCode position
        self.assertIn('dw ErrorCode(v31)@8', md)    # 3006 ErrorCode position

    def test_roomflow_ts_tracks_offsets(self):
        root = Path(__file__).resolve().parents[2]
        src = (root / 'server' / 'src' / 'roomflow.ts').read_text(
            encoding='utf-8')
        self.assertIn('new Uint8Array(12)', src)   # 3006 body
        self.assertIn('new Uint8Array(16)', src)   # 3008 body

    def test_join_room_switch_codes_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        body = '\n'.join(lines[463897:464137])
        # −1 is an if-branch before the switch; the switch holds the rest
        self.assertIn('v51 == 1 && v50 == -1', body)
        for code in ('case -2:', 'case -5:', 'case -6:',
                     'case -20:', 'case -21:', 'case -31:'):
            self.assertIn(code, body)


class ReadExtractStrictTest(TestCase):
    """R62 direction/operand-anchored read extraction (qmemcpy + vtable
    false positives eliminated)."""

    def test_qmemcpy_not_a_wire_read(self):
        from packet_layout_audit import READ_MEMCPY_RE
        self.assertIsNone(READ_MEMCPY_RE.search('qmemcpy(v108 + 2, v109, 172);'))
        self.assertIsNone(READ_MEMCPY_RE.search('qmemcpy(v108 + 2, Src, 172);'))
        m = READ_MEMCPY_RE.search('memcpy(&v109[1], Src, 0x21u);')
        self.assertIsNotNone(m)
        self.assertEqual(int(m.group(2), 0), 0x21)

    def test_vtable_cast_not_a_read(self):
        from packet_layout_audit import READ_DW_RE
        rhs = ('(*(int (__thiscall **)(unsigned __int8 *, int, int, _DWORD))'
               '(*(_DWORD *)v11 + 160))(v11, a2, 0, 0)')
        self.assertIsNone(READ_DW_RE.search(rhs))
        self.assertIsNotNone(READ_DW_RE.search('*(_DWORD *)Src'))
        self.assertIsNotNone(READ_DW_RE.search('*(_DWORD *)((char *)Src + 4)'))

    def test_3002_entry_is_ten_bytes(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        loop = '\n'.join(lines[464901:464910])   # L464902–464910
        self.assertIn('v109[3 * i + 20] = *(_DWORD *)Src', loop)
        self.assertIn('LOWORD(v109[3 * i + 21]) = *(_WORD *)Src', loop)
        self.assertIn('v109[3 * i + 22] = *(_DWORD *)Src', loop)
        self.assertNotIn('qmemcpy', loop)        # UI transfer, not wire


class ChatWireTest(TestCase):
    """5001/5002 chat wire shapes (§8.9) — chat.ts tracks."""

    def test_5001_assembly_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        body = '\n'.join(lines[336845:336882])   # sub_5E8D70
        self.assertIn('memcpy(v9, a3, sizeof(v9))', body)   # 15B opt block
        self.assertIn('*v4 = v7', body)                      # strlen dword
        self.assertIn('memcpy(v5, Destination, v7 + 1)', body)  # text+NUL

    def test_5002_parse_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        body = '\n'.join(lines[465730:465747])   # sub_70C350 parse
        self.assertIn('memcpy(Source, Src, 0xFu)', body)    # 15B name@9
        self.assertIn('v62 = *(_DWORD *)Src', body)         # strlen@24
        self.assertIn('strcpy(Destination, (const char *)Src)', body)

    def test_chat_ts_tracks_offsets(self):
        root = Path(__file__).resolve().parents[2]
        src = (root / 'server' / 'src' / 'chat.ts').read_text(encoding='utf-8')
        for anchor in ('off + 15', '24, text.length', 'body.set(textBytes, 28)'):
            self.assertIn(anchor, src)

    def test_section_89_present(self):
        root = Path(__file__).resolve().parents[2]
        md = (root / 'docs' / 'generated' / 'packet-layout-audit.md'
              ).read_text(encoding='utf-8')
        self.assertIn('### 8.9 5001/5002 聊天雙體全形', md)
        self.assertIn('選配塊 15B@4', md)


class ExitFlowTest(TestCase):
    """3012 dual-form + exit-flow facts (§8.10) — server tracks."""

    def test_3012_dual_form_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        body = '\n'.join(lines[466068:466144])
        self.assertIn('memcpy(&v21, (const void *)a2, sizeof(v21))', body)
        self.assertIn('memcpy(&v24[10], Src, 0x21u)', body)   # form1 cp33
        self.assertIn('for ( i = 0; i < 5; ++i )', body)      # fixed 5-loop
        self.assertIn('memcpy(v24, Src, 0xFu)', body)         # form2 cp15

    def test_section_810_present(self):
        root = Path(__file__).resolve().parents[2]
        md = (root / 'docs' / 'generated' / 'packet-layout-audit.md'
              ).read_text(encoding='utf-8')
        self.assertIn('### 8.10 3012 用戶狀態雙形', md)
        self.assertIn('63B', md)
        self.assertIn('23B', md)

    def test_server_exit_flow_tracks(self):
        root = Path(__file__).resolve().parents[2]
        proto = (root / 'server' / 'src' / 'protocol.ts').read_text(
            encoding='utf-8')
        self.assertIn('C2S_REQ_EXIT_CHANNEL: 3013', proto)
        self.assertIn('C2S_REQ_EXIT_ROOM: 4001', proto)
        flow = (root / 'server' / 'src' / 'roomflow.ts').read_text(
            encoding='utf-8')
        self.assertIn('leaveAll', flow)


class InviteFlowTest(TestCase):
    """4003/3012 invite wire shapes (§8.11) — invite.ts tracks."""

    def test_4003_assembly_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        # buffer gap: v406[19] @esp+4A00 → v407 @esp+4A13 = 19B body
        decls = '\n'.join(lines[587299:587312])
        self.assertIn('_BYTE v406[19]', decls)
        self.assertIn('_BYTE v407[8173]', decls)
        site = '\n'.join(lines[588376:588382])
        self.assertIn('*(_DWORD *)v406 = v411', site)
        self.assertIn('memcpy(&v406[4], v410, 0xFu)', site)

    def test_section_811_present(self):
        root = Path(__file__).resolve().parents[2]
        md = (root / 'docs' / 'generated' / 'packet-layout-audit.md'
              ).read_text(encoding='utf-8')
        self.assertIn('### 8.11 4003/3012 邀請流全形', md)
        self.assertIn('體長 19B', md)

    def test_invite_ts_tracks(self):
        root = Path(__file__).resolve().parents[2]
        src = (root / 'server' / 'src' / 'invite.ts').read_text(
            encoding='utf-8')
        self.assertIn('new Uint8Array(23)', src)   # form2 body
        self.assertIn('body.length < 19', src)     # 4003 size floor


class UserInfoSegmentTest(TestCase):
    """3004 UserInfo segment evidence narrowing (R66, 8.8)."""

    def test_real_parse_locus_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        decl = lines[379767]                       # L379768
        self.assertIn('CInterfaceLayer_ClubLobby::sub_644C40', decl)
        body = '\n'.join(lines[379880:380095])
        self.assertIn('memcpy(v74, a3, 0x21u)', body)      # cp33 name
        self.assertIn('memcpy(v75, a3 + 33, 0x11u)', body) # cp17 @33
        self.assertIn('memcpy(Str, a3, 0xFu)', body)       # cp15 form

    def test_thunk_has_no_body_reads(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        thunk = '\n'.join(lines[379582:379595])   # sub_644670
        self.assertIn('+ 160)', thunk)            # vtable-160 dispatch
        self.assertNotIn('memcpy', thunk)         # pure thunk


class AvatarFlowTest(TestCase):
    """8xxx avatar flow facts (§8.12) — avatar.ts tracks."""

    def test_8036_send_lengths_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        row = next(r for r in (root / 'docs' / 'generated' / 'opcodes.md'
                              ).read_text(encoding='utf-8').splitlines()
                   if r.startswith('| 8036 |'))
        self.assertIn('4,20,24,34,73', row)      # five variant lengths

    def test_8037_errorcode_first(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        body = '\n'.join(lines[393829:393845])
        self.assertIn('v122 = *a2', body)        # ErrorCode first dword
        self.assertIn('switch ( v122 )', body)

    def test_8039_three_dw_trace(self):
        root = Path(__file__).resolve().parents[2]
        row = next(r for r in (root / 'docs' / 'generated'
                              / 'primary-receive.md').read_text(
            encoding='utf-8').splitlines() if r.startswith('| 8039 |'))
        self.assertIn('4×3', row)

    def test_avatar_ts_tracks(self):
        root = Path(__file__).resolve().parents[2]
        src = (root / 'server' / 'src' / 'avatar.ts').read_text(
            encoding='utf-8')
        self.assertIn('4, 20, 24, 34, 73', src)
        self.assertIn('new Uint8Array(12)', src)  # 8039 body
        self.assertIn('new Uint8Array(8)', src)   # 8037 case-2 body

    def test_8037_case2_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        body = '\n'.join(lines[393885:393895])
        self.assertIn('v115 = *(_DWORD *)Src', body)      # result dword
        item = '\n'.join(lines[393838:393862])
        self.assertIn('button_character_top_create', '\n'.join(
            lines[393930:393945]))                        # success UI anchor
        self.assertIn('for ( i = 0; i < (int)v118; ++i )', item)


class ReliableEndpointTest(TestCase):
    """32118 report body 2,4,4 (tcp.md L44) — reliable.ts tracks."""

    def test_report_body_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        tcp = (root / 'docs' / 'tcp.md').read_text(encoding='utf-8')
        self.assertIn('18-byte 框，body `2,4,4`', tcp)
        self.assertIn('不能當成回覆 ACK', tcp)   # endpoint caveat

    def test_reliable_ts_tracks(self):
        root = Path(__file__).resolve().parents[2]
        src = (root / 'server' / 'src' / 'reliable.ts').read_text(
            encoding='utf-8')
        self.assertIn('getUint16(0, true)', src)   # 2B reported ID
        self.assertIn('getUint32(2, true)', src)   # 4B arg1
        self.assertIn('getUint32(6, true)', src)   # 4B arg2

    def test_section_814_present(self):
        root = Path(__file__).resolve().parents[2]
        md = (root / 'docs' / 'generated' / 'packet-layout-audit.md'
              ).read_text(encoding='utf-8')
        self.assertIn('### 8.14 32118 可靠送達回報端點', md)
        self.assertIn('2,4,4', md)


class Special8054Test(TestCase):
    """8054 full frame (§8.15) — avatar.ts encodeSpecial8054 tracks."""

    def test_8054_frame_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        body = '\n'.join(lines[395190:395211])
        self.assertIn('*(_DWORD *)(this + 500) = *a2', body)     # dw@0
        self.assertIn('memcpy((void *)(this + 484), a2 + 1, 4u)', body)  # dw@4
        self.assertIn('for ( i = 0; i < 12; ++i )', body)        # 12-loop
        self.assertIn('*(_DWORD *)(this + 8 * i + 220) = *Src++', body)

    def test_avatar_ts_8054_tracks(self):
        root = Path(__file__).resolve().parents[2]
        src = (root / 'server' / 'src' / 'avatar.ts').read_text(
            encoding='utf-8')
        self.assertIn('new Uint8Array(56)', src)
        self.assertIn('8 + i * 4', src)

    def test_section_815_present(self):
        root = Path(__file__).resolve().parents[2]
        md = (root / 'docs' / 'generated' / 'packet-layout-audit.md'
              ).read_text(encoding='utf-8')
        self.assertIn('### 8.15 8054 建角特化全框', md)
        self.assertIn('56B', md)


class Special80448052Test(TestCase):
    """8044-Special1/8052 full frames (§8.16) — avatar.ts tracks."""

    def test_8044_frame_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        body = '\n'.join(lines[395586:395611])
        self.assertIn('if ( *a2 == 0 )', body)               # guard
        self.assertIn('*(this + 79) = a2[1]', body)          # 13 params
        self.assertIn('Src = a2 + 14', body)                 # values start
        self.assertIn('for ( i = 0; i < 12; ++i )', body)    # 12-loop

    def test_8052_frame_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        body = '\n'.join(lines[395230:395262])
        self.assertIn('*(_DWORD *)(this + 496) = *(_DWORD *)(a2 + 2)', body)
        self.assertIn('for ( i = 0; i < *(_DWORD *)(this + 496); ++i )', body)
        self.assertIn('memcpy(&v7[1], Src, 0x17u)', body)    # 23B block

    def test_avatar_ts_frames_track(self):
        root = Path(__file__).resolve().parents[2]
        src = (root / 'server' / 'src' / 'avatar.ts').read_text(
            encoding='utf-8')
        self.assertIn('new Uint8Array(104)', src)   # 8044 frame
        self.assertIn('entries.length * 54', src)   # 8052 entry size

    def test_section_816_present(self):
        root = Path(__file__).resolve().parents[2]
        md = (root / 'docs' / 'generated' / 'packet-layout-audit.md'
              ).read_text(encoding='utf-8')
        self.assertIn('### 8.16 8044-Special1/8052 全框逐讀 map', md)
        self.assertIn('104B', md)


class Special8044V2Test(TestCase):
    """8044-Special2 full frame (§8.17) — avatar.ts encodeSpecial8044v2 tracks."""

    def test_frame_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        body = '\n'.join(lines[400248:400290])
        self.assertIn('v136 = *a2', body)                         # dispatch dw
        self.assertIn('if ( v136 == 1 )', body)                   # variant branch
        self.assertIn('for ( i = 0; i < (int)v133; ++i )', body)  # variant-1 loop
        tail = '\n'.join(lines[400613:400621])
        self.assertIn('== 15 )', tail)                            # state guard
        self.assertIn('for ( j = 0; j < 12; ++j )', tail)         # 12-tail loop

    def test_avatar_ts_tracks(self):
        root = Path(__file__).resolve().parents[2]
        src = (root / 'server' / 'src' / 'avatar.ts').read_text(
            encoding='utf-8')
        self.assertIn('encodeSpecial8044v2', src)

    def test_section_817_present(self):
        root = Path(__file__).resolve().parents[2]
        md = (root / 'docs' / 'generated' / 'packet-layout-audit.md'
              ).read_text(encoding='utf-8')
        self.assertIn('### 8.17 8044-Special2', md)
        self.assertIn('變體分派族', md)


class RoomFlow6017Test(TestCase):
    """6017/6030 receive maps (§8.18) — room-advanced flow family."""

    def test_6030_frame_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        body = '\n'.join(lines[580385:580560])
        self.assertIn('v43 = *a2', body)                       # count@0
        self.assertIn('for ( i = 0; i < v43; ++i )', body)     # entry loop
        self.assertIn('memcpy(Str1, Src, 0xFu)', body)         # 15B name
        self.assertIn('for ( j = 0; j < 14; ++j )', body)      # 14dw loop
        self.assertIn('for ( k = 0; k < v53; ++k )', body)     # item loop

    def test_6017_handler_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        body = '\n'.join(lines[579295:579410])
        self.assertIn('memcpy((char *)v238 + 1, Src, 0xFu)', body)  # name
        self.assertIn('for ( i = 0; i < v239; ++i )', body)         # loop
        self.assertIn('memcpy(m + 952, Src, 0x11u)', body)          # 17B
        self.assertIn('for ( j = 0; j < 6; ++j )', body)            # 6dw loop
        # Section B: variant key (1|2) — R75
        bsec = '\n'.join(lines[579919:579952])
        self.assertIn('v246 == 1 || v246 == 2', bsec)               # variant
        # Section C (R86 correction): single 15B read; the 10-iter loop
        # is UI-only (no Src reads after the cp15).
        csec = '\n'.join(lines[580109:580310])
        self.assertIn('memcpy(Str2, Src, 0xFu)', csec)
        self.assertIn('Src = (char *)Src + 15', csec)
        self.assertIn('for ( k = 0; k < 10', csec)                  # UI loop

    def test_section_818_present(self):
        root = Path(__file__).resolve().parents[2]
        md = (root / 'docs' / 'generated' / 'packet-layout-audit.md'
              ).read_text(encoding='utf-8')
        self.assertIn('### 8.18 房進階流 6017/6030 收方 map', md)
        self.assertIn('12 碼族 dispatch', md)


class RoomFamily6033Test(TestCase):
    """6033 full frame + 6039/6041 key heads (§8.19) — 12-code family."""

    def test_6033_frame_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        body = '\n'.join(lines[581591:581612])
        self.assertIn('v10 = *a2', body)            # dw@0
        self.assertIn('v9 = a2[1]', body)           # dw@4
        self.assertIn('result[1188] = a2[3]', body)  # dw@12 (a2[2] skipped)
        self.assertIn('v8 = a2[4]', body)           # dw@16 mode key
        self.assertIn('result[1192] = a2[5]', body)  # dw@20
        self.assertIn('v10 == 1 && v9 == 0', body)  # guard

    def test_6039_6041_key_heads(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        b39 = '\n'.join(lines[582535:582552])
        self.assertIn('v20 = *a2', b39)             # byte variant key
        self.assertIn('if ( v20 == 1 )', b39)
        b41 = '\n'.join(lines[582597:582604])
        self.assertIn('v16 = *a2', b41)             # byte key != 0

    def test_section_819_present(self):
        root = Path(__file__).resolve().parents[2]
        md = (root / 'docs' / 'generated' / 'packet-layout-audit.md'
              ).read_text(encoding='utf-8')
        self.assertIn('### 8.19 12 碼族逐個開圖', md)
        self.assertIn('24B', md)


class RoomFamilyCompleteTest(TestCase):
    """12-code family completion (§8.20) — 6084/6087/6090/6122/6054 shapes."""

    def test_boolean_pair_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        b84 = '\n'.join(lines[586094:586109])
        self.assertIn('*(this + 1640) = *a2 != 0', b84)  # 6084 flag
        self.assertIn('*(this + 1641) = *a2 != 0', b84)  # 6087 flag

    def test_6090_zero_wire_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        body = '\n'.join(lines[577248:577269])
        self.assertIn('v7 = 10', body)
        self.assertIn('v7 = 6', body)                    # state==5 → 6
        self.assertIn('for ( i = 0; i < v7; ++i )', body)

    def test_block_heads_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        b6122 = '\n'.join(lines[596348:596353])
        self.assertIn('memcpy((void *)(this + 1703), a2, 0xFu)', b6122)
        b6054 = '\n'.join(lines[594243:594248])
        self.assertIn('Src = (void *)(a2 + 17)', b6054)  # 17B block

    def test_section_820_present(self):
        root = Path(__file__).resolve().parents[2]
        md = (root / 'docs' / 'generated' / 'packet-layout-audit.md'
              ).read_text(encoding='utf-8')
        self.assertIn('### 8.20 12 碼族全表定案', md)
        self.assertIn('12/12 全開圖', md)


class ChainOffsets3002Test(TestCase):
    """3002 chain TRUE offsets (§8.21) — the R53 off-by-3 correction."""

    def test_src_advances_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        body = '\n'.join(lines[464872:464907])
        # The b1 read then +1 — the source of the old off-by-3
        self.assertIn('LOBYTE(v109[39]) = *(_BYTE *)Src', body)
        self.assertIn('Src = (char *)Src + 1', body)
        # word pair = ONE v109[18] slot (the real "user entry")
        self.assertIn('LOWORD(v109[18]) = *(_WORD *)Src', body)
        self.assertIn('HIWORD(v109[18]) = *(_WORD *)Src', body)
        # entry loop dw+w2+dw
        self.assertIn('LOWORD(v109[3 * i + 21]) = *(_WORD *)Src', body)

    def test_avatar_ts_true_slots(self):
        root = Path(__file__).resolve().parents[2]
        src = (root / 'server' / 'src' / 'roomlist.ts').read_text(
            encoding='utf-8')
        # correction #9 wire offsets: roomNo@62, players/watchers w2@95/97
        self.assertIn('setUint32(62, r.roomNo', src)
        self.assertIn('setUint16(95, r.players', src)
        self.assertIn('setUint16(97, r.watchers', src)
        self.assertNotIn('headerOff + 96', src)  # old wrong slot gone

    def test_section_821_present(self):
        root = Path(__file__).resolve().parents[2]
        md = (root / 'docs' / 'generated' / 'packet-layout-audit.md'
              ).read_text(encoding='utf-8')
        self.assertIn('### 8.21 3002 鏈真偏移修正', md)
        self.assertIn('off-by-3', md)


class Assembly8043Test(TestCase):
    """8043 five-site family (§8.22) — variant A/B/C shapes verbatim."""

    def test_variant_a_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        body = '\n'.join(lines[399906:399916])
        self.assertIn('*(_DWORD *)v7 = 0', body)               # key 0
        self.assertIn('memcpy(&v7[4], (const void *)(this + 332), 0x17u)', body)
        self.assertIn('*(_DWORD *)&v7[31] = v6', body)         # -1 sentinel
        self.assertIn('sub_C6E600(8043', body)

    def test_variant_b_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        body = '\n'.join(lines[399931:399941])
        self.assertIn('*(_DWORD *)v7 = 1', body)               # key 1
        self.assertIn('*(_DWORD *)&v7[43] = a6', body)         # 5th param dw

    def test_five_sites(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace')
        self.assertEqual(text.count('sub_C6E600(8043'), 7)      # seven call sites

    def test_section_822_present(self):
        root = Path(__file__).resolve().parents[2]
        md = (root / 'docs' / 'generated' / 'packet-layout-audit.md'
              ).read_text(encoding='utf-8')
        self.assertIn('### 8.22 8043 七組裝站三形定案', md)
        self.assertIn('35B', md)


class Semantics6122Test(TestCase):
    """6122 name = player-match key (§8.23) — consumption-side evidence."""

    def test_consumption_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        body = '\n'.join(lines[567429:567437])
        self.assertIn('strcmp((const char *)(this + 1703), '
                      '(const char *)(this + 60 * n + 352))', body)
        # local-player slot + sprite_my_pog highlight branch
        ctx = '\n'.join(lines[567419:567428])
        self.assertIn('sprite_my_pog', ctx)
        self.assertIn('this + 1688', ctx)

    def test_section_823_present(self):
        root = Path(__file__).resolve().parents[2]
        md = (root / 'docs' / 'generated' / 'packet-layout-audit.md'
              ).read_text(encoding='utf-8')
        self.assertIn('### 8.23 6132 玩家鍵＋6054 房密碼', md)
        self.assertIn('玩家比對鍵', md)


class Semantics6054Test(TestCase):
    """6054 17B block = room password (§8.23) — UI anchor evidence."""

    def test_roompass_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        body = '\n'.join(lines[594244:594256])
        self.assertIn('memcpy(Source, (const void *)a2, 0x11u)', body)
        self.assertIn('"textinput_roompass"', body)     # UI anchor
        self.assertIn('strcpy(v11 + 1269, Source)', body)  # stored
        self.assertIn('strlen(Source) != 0', body)      # has-password state

    def test_section_823_updated(self):
        root = Path(__file__).resolve().parents[2]
        md = (root / 'docs' / 'generated' / 'packet-layout-audit.md'
              ).read_text(encoding='utf-8')
        self.assertIn('6054 17B 塊＝房間密碼', md)
        self.assertIn('textinput_roompass', md)


class AuditInventoryTest(TestCase):
    """R91 three-class inventory (§8.24) — fixes locked, lists present."""

    def test_no_synthetic_names_in_server(self):
        root = Path(__file__).resolve().parents[2]
        src = (root / 'server' / 'src' / 'server.ts').read_text(
            encoding='utf-8')
        self.assertNotIn('`u${s.userId}`', src)     # synthetic sender gone
        self.assertNotIn('`u${other.userId}`', src)  # synthetic target gone
        self.assertIn('accountName(s.userId)', src)
        self.assertIn('accountName(other.userId', src)

    def test_id_slot_not_corrupted(self):
        root = Path(__file__).resolve().parents[2]
        src = (root / 'server' / 'src' / 'roomlist.ts').read_text(
            encoding='utf-8')
        self.assertIn('roomNo', src)  # real room number in the key slot (#9)
        self.assertNotIn('topPoints', src)           # old wrong API gone

    def test_section_824_present(self):
        root = Path(__file__).resolve().parents[2]
        md = (root / 'docs' / 'generated' / 'packet-layout-audit.md'
              ).read_text(encoding='utf-8')
        self.assertIn('### 8.24 疑慮/硬編碼/缺失三類盤點', md)
        self.assertIn('修正案 **7 件**', md)


class InviteForm1Test(TestCase):
    """3012 form 1 (63B) verbatim (§8.11 extended, R92)."""

    def test_form1_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        body = '\n'.join(lines[466062:466088])
        self.assertIn('if ( v21 == 1 )', body)               # form key
        self.assertIn('memcpy(&v24[10], Src, 0x21u)', body)  # cp33 name
        self.assertIn('for ( i = 0; i < 5; ++i )', body)     # 5-word rows
        self.assertIn('memcpy((char *)&v22[1] + 2 * i, Src, 2u)', body)

    def test_avatar_ts_tracks(self):
        root = Path(__file__).resolve().parents[2]
        src = (root / 'server' / 'src' / 'invite.ts').read_text(
            encoding='utf-8')
        self.assertIn('encodeInvite3012Form1', src)
        self.assertIn('new Uint8Array(63)', src)


class DispatchPairingLockTest(TestCase):
    """R93 correction #8 — the 6084-6132 dispatch pairing (raw verbatim)."""

    def test_pairing_verbatim(self):
        root = Path(__file__).resolve().parents[2]
        lines = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace').splitlines()
        body = '\n'.join(lines[576668:576692])
        self.assertIn('case 6087:\n          sub_823BA0', body)   # 6087=flag1640
        self.assertIn('case 6090:\n          sub_823C00', body)   # 6090=flag1641
        self.assertIn('case 6122:\n          sub_80EF80', body)   # 6122=refresh
        self.assertIn('case 6132:\n          sub_83BDF0', body)   # 6132=name
        # 6084 is a vtable call (method 196) — NOT sub_823BA0
        self.assertIn('case 6084:\n          (*(void (__thiscall **)', body)


class FormDispatch3004LockTest(TestCase):
    """R94: 3004 S→C form-dispatch table (sub_644C40, selector a2=v19)."""

    def test_3004_form_dispatch_locked(self):
        root = Path(__file__).resolve().parents[2]
        src = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace')
        for anchor in ['CInterfaceLayer_ClubLobby::sub_644C40(unsigned __int8 *this, int a2, char *a3',
                       'v19 = a2;', 'else if ( v19 == 1021 )']:
            self.assertIn(anchor, src)
        i = src.rindex('CInterfaceLayer_ClubLobby::sub_644C40(unsigned __int8 *this, int a2, char *a3')
        body = src[i:i + 60000]
        for marker in ['case 0:', 'case 2:', 'case 3:', 'case 4:', 'case 41:',
                       'v70 = *(_DWORD *)a3;', 'v58 = *a3;',
                       'memcpy(v65, a3, 0x21u)', 'v63 = *(_WORD *)(a3 + 51)',
                       'memcpy(&v66, v69, 2 * v63)']:
            self.assertIn(marker, body, marker)
        audit = (root / 'tools' / 'audit' / 'packet_layout_audit.py').read_text(
            encoding='utf-8')
        self.assertIn('3004 形態分派表', audit)
        self.assertIn('UserInfo 鏈形', audit)



class RequestPairingTest(TestCase):
    """R95: 6016/6029 request senders (verbatim) + the {0,16} guard."""

    def test_request_senders_locked(self):
        root = Path(__file__).resolve().parents[2]
        src = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace')
        # 6016 sender: body [dw 0] via sub_C6E600
        i = src.index('sub_C6E600(6016,')
        body16 = src[i - 700:i + 200]
        self.assertIn('v1 = 0;', body16)
        self.assertIn('sub_C6E650(32118, 6016, v4, v3)', body16)
        # 6029 sender: body [dw Src], guard slot v3+4740 in {0,16}
        j = src.index('sub_C6E600(6029,')
        body29 = src[j - 900:j + 200]
        self.assertIn('v4 = Src;', body29)
        self.assertIn('*(_DWORD *)(v3 + 4740) == 0', body29)
        self.assertIn('sub_C6E650(32118, 6029, v8, v6)', body29)
        audit = (root / 'tools' / 'audit' / 'packet_layout_audit.py').read_text(
            encoding='utf-8')
        self.assertIn('R95 請求對偶', audit)


class Member6017MapTest(TestCase):
    """R96: 6017 op-forms (room-roster.md 38-point map is the authority)."""

    def test_op1_field_map_locked(self):
        root = Path(__file__).resolve().parents[2]
        roster = (root / 'docs' / 'generated' / 'room-roster.md').read_text(
            encoding='utf-8')
        for anchor in ['| 1 | 8 | 15 | 813D69 | EBP-1123 | GameID',
                       '| 1 | 23 | 4 | 813ED6 | R+736 | iChief',
                       '| 1 | 35 | 1 | 813FBD | R+700 | btUserSex',
                       '| 1 | 37 | 4 | 813FFF | R+684 | iLevel',
                       '| 1 | 65 | 4 | 8140D7 | EBP-64 | n',
                       '| 1 | 102+4n | 4 | 8142F9 | R+928+4j | Mission%d']:
            self.assertIn(anchor, roster, anchor)
        audit = (root / 'tools' / 'audit' / 'packet_layout_audit.py').read_text(
            encoding='utf-8')
        self.assertIn('6017 op 形全圖', audit)
        self.assertIn('encode6017Op1', audit)


class TeamChange6020Test(TestCase):
    """R97: 6020 team-change sender + 6017 op-2 hit arm map."""

    def test_6020_and_op2_locked(self):
        root = Path(__file__).resolve().parents[2]
        src = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace')
        i = src.index('sub_C6E600(6020,')
        body = src[i - 500:i + 200]
        self.assertIn('v2 = Src;', body)
        self.assertIn('sub_C6E650(32118, 6020, v5, v4)', body)
        roster = (root / 'docs' / 'generated' / 'room-roster.md').read_text(
            encoding='utf-8')
        for anchor in ['| 2 | 27 | 4 | 815831 | R+704',
                       '| 2 | 35 | 4 | 815900 | R+48 | iClubLogo',
                       '| 2 | 39 | 4 | 815924 | R+696 | iSlotNum',
                       '| 3 | 8 | 15 | 815F15 | EBP-44 | 查名']:
            self.assertIn(anchor, roster, anchor)
        audit = (root / 'tools' / 'audit' / 'packet_layout_audit.py').read_text(
            encoding='utf-8')
        self.assertIn('op 族＋6020 改隊', audit)


class FlowSignal3003Test(TestCase):
    """R98: 3003 six-form C→S family (§8.21.2) — senders locked."""

    def test_3003_six_senders_locked(self):
        root = Path(__file__).resolve().parents[2]
        src = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace')
        self.assertNotIn('case 3003:', src)  # C→S only, no receiver
        for anchor in ['sub_C6E600(3003, 0, v3)',                       # empty
                       'sub_C6E600(3003, (char *)&v2 - (char *)&v1, &v1)',  # [dw 2]
                       'sub_C6E600(3003, v14 - (_BYTE *)v13, v13)',     # [dw 2][dw 0]
                       'sub_C6E600(3003, (char *)&v4 - (char *)v3, v3)',   # [dw k][dw a2]
                       'sub_C6E600(3003, (char *)&v3 - (char *)v2, v2)',   # [dw 0][dw a1]
                       'sub_C6E600(3003, (char *)&v3 - (char *)&v2, &v2)']:  # [dw Src]
            self.assertIn(anchor, src, anchor)
        audit = (root / 'tools' / 'audit' / 'packet_layout_audit.py').read_text(
            encoding='utf-8')
        self.assertIn('3003 六形表', audit)
        self.assertIn('3003 段界問題就此了結', audit)


class AvatarForm8036Test(TestCase):
    """R99: 8036 five-form map (verbatim senders + creation-normal names)."""

    def test_five_form_map_locked(self):
        root = Path(__file__).resolve().parents[2]
        src = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace')
        for anchor in ['sub_C6E600(8036, (char *)&v8 - (char *)v7, v7)',    # key0 24B
                       'sub_C6E600(8036, v10 - v9, v9)',                    # key2 73B
                       'sub_C6E600(8036, (char *)&v8 - (char *)&v7, &v7)',  # key3 4B
                       'sub_C6E600(8036, (char *)&v10 - (char *)v9, v9)',   # key1 34B
                       'sub_C6E600(8036, (char *)&v6 - (char *)v5, v5)']:   # key5 20B
            self.assertIn(anchor, src, anchor)
        # key anchors: Src=2 create, Src=3 name check, key5 guard +284==6
        self.assertIn('Src = 2;', src)
        self.assertIn('if ( result == 6 )', src)
        creation = (root / 'docs' / 'generated' / 'creation-normal.md').read_text(
            encoding='utf-8')
        for anchor in ['膚色碼 +216 | 身高 +220', 'charactertype +212',
                       'skincolor +216', '各寫 +208＝0 / 1 / 2']:
            self.assertIn(anchor, creation, anchor)
        audit = (root / 'tools' / 'audit' / 'packet_layout_audit.py').read_text(
            encoding='utf-8')
        self.assertIn('8036 五形表', audit)


class RoomControlTest(TestCase):
    """R100: 15301 ready toggle + 6022/6046 start/pause senders."""

    def test_room_controls_locked(self):
        root = Path(__file__).resolve().parents[2]
        src = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace')
        # 15301 empty-body ready toggle
        self.assertIn('sub_C6E600(15301, 0, v1)', src)
        # 6022/6046 in one dispatcher sub_812240 (a1 != 0 branch)
        i = src.index('sub_C6E600(6022,')
        body = src[i - 400:i + 700]
        self.assertIn('if ( a1 != 0 )', body)
        self.assertIn('sub_C6E600(6046,', body)
        audit = (root / 'tools' / 'audit' / 'packet_layout_audit.py').read_text(
            encoding='utf-8')
        self.assertIn('R100 房控請求族', audit)
        self.assertIn('R+704=status/準備槽', audit)


class RoomRow3002CorrectionTest(TestCase):
    """R101 correction #9: 3002 = one room row per frame (99+10n)."""

    def test_dispatch_head_and_row_locked(self):
        root = Path(__file__).resolve().parents[2]
        src = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace')
        i = src.index('v111 = a2[1];')
        head = src[i:i + 900]
        self.assertIn('switch ( v111 )', head)
        self.assertIn('case 1:', head)
        # case-0 page arm reads v112 conditionally
        self.assertIn('v112 = *(_DWORD *)Src;', head)
        # 6025 = Process_StartGame [dw ErrorCode]
        j = src.rindex('sub_AAB840(_DWORD **this, _DWORD *a2, int a3)')
        body = src[j:j + 12000]  # huge frame decls push the body deep
        self.assertIn('Process_StartGame ErrCode', body)
        self.assertIn('T_MSG_NET_012', body)
        audit = (root / 'tools' / 'audit' / 'packet_layout_audit.py').read_text(
            encoding='utf-8')
        self.assertIn('3002 真形', audit)
        self.assertIn('修正案#9', audit)
        self.assertIn('6025=Process_StartGame', audit)


class GameidRenameFlowTest(TestCase):
    """R105 gameid rename flow: request send sites + receiver read arms +
    UI id/name slots + message-text semantics (both sides of the wire)."""

    def test_request_send_sites(self):
        root = Path(__file__).resolve().parents[2]
        src = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace')
        # 8100: empty-body build (PopupRenameConfirm mode case 0)
        i = src.index('v7 = sub_C6E600(8100, 0, v5);')
        win = src[i - 300:i + 100]
        self.assertIn('*(_DWORD *)(this + 188) == 0', win)
        # 8102 (PopupRename::sub_7C2B00): [dw id=v27[240]][cp15 name=v27+221]
        i = src.index('v62 = sub_C6E600(8102, v60 - v59, v59);')
        win = src[i - 300:i + 100]
        self.assertIn('*(_DWORD *)v59 = *((_DWORD *)v27 + 60);', win)
        self.assertIn('memcpy(&v59[4], v27 + 221, 0xFu);', win)
        # 8104 (PopupRenameConfirm): [dw id=this+740][cp15 name=this+721]
        j = src.index('v38 = sub_C6E600(8104, v36 - v35, v35);')
        win = src[j - 300:j + 100]
        self.assertIn('*(_DWORD *)v35 = *(_DWORD *)(this + 740);', win)
        self.assertIn('memcpy(&v35[4], (const void *)(this + 721), 0xFu);', win)

    def test_receiver_read_arms(self):
        root = Path(__file__).resolve().parents[2]
        src = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace')
        # 8101 kind1 (sub_6AE790): [b kind][b sub][dw id@2][cp15 name@6][dw A@21][dw B@25]
        i = src.index('__thiscall sub_6AE790(int this, _BYTE *a2, int a3)\n{')
        win = src[i:i + 2000]
        self.assertIn('v32 = *a2;', win)            # b kind@0
        self.assertIn('Src = a2 + 1;', win)         # cursor +1 (byte field)
        self.assertIn('v31 = *(_BYTE *)Src;', win)  # b sub@1
        self.assertIn('*(_DWORD *)(this + 192) = *(_DWORD *)Src;', win)  # dw id@2
        self.assertIn('memcpy((void *)(this + 196), Src, 0xFu);', win)   # name@6
        self.assertIn('v34 = *(_DWORD *)Src;', win)  # dw A@21
        self.assertIn('v33 = *(_DWORD *)Src;', win)  # dw B@25
        # 8103 (sub_6AED50): [dw result@0] (a2 is int* — a2+1 = +4)
        j = src.index('__thiscall sub_6AED50(_DWORD **this, int *a2, int a3)\n{')
        win = src[j:j + 1500]
        self.assertIn('v31 = *a2;', win)
        self.assertIn('Src = a2 + 1;', win)
        # 8105 (sub_6AF160): [b result@0] (a2 is char* — a2+1 = +1)
        k = src.index('__thiscall sub_6AF160(_DWORD **this, char *a2, int a3)\n{')
        win = src[k:k + 1500]
        self.assertIn('v24 = *a2;', win)
        self.assertIn('Src = a2 + 1;', win)

    def test_ui_id_name_slots(self):
        # PopupRename::sub_7C2830 case 0/3 fill this+240 (id) and the
        # +204/+221 name slots; the 8102 builder sends v27[240]/v27+221.
        root = Path(__file__).resolve().parents[2]
        src = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace')
        i = src.index(
            'PopupRename::sub_7C2830(int this, int a2, int a3, int a4)\n{')
        win = src[i:i + 2500]
        self.assertIn('switch ( *(_DWORD *)(this + 188) )', win)
        self.assertIn('case 0:', win)
        self.assertIn('case 3:', win)
        self.assertIn('*(_DWORD *)(this + 240) = *Src;', win)
        self.assertIn('memcpy((void *)(this + 221), (const void *)(a3 + 32), 0xFu);',
                      win)

    def test_message_text_semantics(self):
        root = Path(__file__).resolve().parents[2]
        src = (root / 'FreeStyleU_DEVM.exe.c').read_text(
            encoding='utf-8', errors='replace')
        # 8103 result texts: 1 ok / 0 taken / -1 charset (T_MSG_CHAR_012/013)
        self.assertIn('T_MSG_CHAR_012', src)
        self.assertIn('T_MSG_CHAR_013', src)
        # 8105 result text: T_MSG_CHAR_020 (change failure)
        self.assertIn('T_MSG_CHAR_020', src)
        # rename-family texts: 001/002 暱稱變更, 003 帳號變更, 005 名稱規則
        self.assertIn('T_MSG_RENAME_001', src)
        self.assertIn('T_MSG_RENAME_003', src)
        self.assertIn('T_MSG_RENAME_005', src)
        self.assertIn('T_MSG_RENAME_007', src)

    def test_census_fixes_locked(self):
        # R105 census: underscore-returning handler bodies + (_BYTE*) width
        root = Path(__file__).resolve().parents[2]
        audit = (root / 'tools' / 'audit' / 'packet_layout_audit.py').read_text(
            encoding='utf-8')
        self.assertIn("line[:1] == '_'", audit)
        self.assertIn('READ_B_RE', audit)

    def test_server_side_binds_evidence(self):
        root = Path(__file__).resolve().parents[2]
        gid = (root / 'server' / 'src' / 'gameid.ts').read_text(encoding='utf-8')
        self.assertIn('sub_6AE790', gid)
        self.assertIn('L543683', gid)
        self.assertIn('L544469', gid)
        self.assertIn('L544484', gid)
        proto = (root / 'server' / 'src' / 'protocol.ts').read_text(encoding='utf-8')
        for mid in ('C2S_REQ_GAMEID: 8100', 'S2C_GAMEID_INFO: 8101',
                    'C2S_REQ_RENAME_GAMEID: 8102', 'S2C_RENAME_GAMEID_RES: 8103',
                    'C2S_REQ_CHANGE_GAMEID: 8104', 'S2C_CHANGE_GAMEID_RES: 8105'):
            self.assertIn(mid, proto)
