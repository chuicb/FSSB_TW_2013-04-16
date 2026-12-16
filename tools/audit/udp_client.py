"""CUDPClient reliability audit: DPM double-send, reliable queue, and peer model.

`old_sourcefile/CUDPClient.h/.cpp` (cp949, SHA-pinned) is the *other end's* UDP stack for
the 20-byte packet layer that [packet-wire](generated/packet-wire.md) recovered. Its
dependencies (Packet.h, CReceiver.h, CReliableSender.h, CPeerMap, CListBuffer,
CLurkerTimer) are not in the archive, so this tool pins only what the surviving files
prove: the DPM double-send method, the reliable/unreliable send paths, the peer-ID model,
and the system queue. No sockets; the DPM model below is arithmetic on IDs.
"""

from __future__ import annotations

import argparse

from client import exports, publish, require, row, table

ROOT_HINT = 'old_sourcefile/'

DIGESTS = {
    'CUDPClient.h': ('cp949', '4630993fe2463c413e4c1e9d5ea27fb89e22e7a7afaefc1dffc974243d85955c'),
    'CUDPClient.cpp': ('cp949', 'b9ab827e399f64a1084b6de685e93866e970bf2965ff5f4f0ce36f74cb893c23'),
    'CUDPPacketCoder.h': ('cp949', '825f54c3f2d3b6ac739c8e72d7e3009caee21571814beb3d99531031fa2a9166'),
    'CUDPPacketCoder.cpp': ('cp949', '074eab1130198f4b5b11e90e2dd7108c20cc024d278201dec0c2f2596d61a06a'),
}


def artifact(name: str) -> str:
    from hashlib import sha256
    from pathlib import Path

    encoding, digest = DIGESTS[name]
    data = (Path(__file__).resolve().parents[2] / ROOT_HINT / name).read_bytes()
    require(sha256(data).hexdigest() == digest, f'{name} digest')
    return data.decode(encoding)


# (area, claim, needle in source, source file)
FACTS = [
    ('DPM', 'PacketID 自增，>65534 回 1（0 為保留號）', 'if(m_uDPMPacketID > 65534)', 'CUDPClient.cpp'),
    ('DPM', '0 號包只備好、不處理（Initialize 預建 0 號 DPM 包）', '0번 패킷은 그냥 만들어둔다', 'CUDPClient.cpp'),
    ('DPM', 'DPM 包的 PacketType 為 PACKET_TYPE_DPM', 'SetPacketType(PACKET_TYPE_DPM)', 'CUDPClient.cpp'),
    ('DPM', 'Send_DPM 只由客戶端送向 Host', '호스트로만 보내는 메소드이다', 'CUDPClient.cpp'),
    ('DPM', '每送一次把前一包（m_DPMPacketComposer）與本包一起交 SendDPMTo；成功才把本包存為前包', 'SendDPMTo(m_DPMPacketComposer, PacketComposer', 'CUDPClient.cpp'),
    ('DPM', '新包 ID 由 GenDPMPacketID 寫入 PacketID 欄', 'PacketComposer.SetPacketID(usPacketID)', 'CUDPClient.cpp'),
    ('連線', 'Connect 送 PACKET_TYPE_CONN（不可靠直送）', 'SetPacketType(PACKET_TYPE_CONN)', 'CUDPClient.cpp'),
    ('連線', 'Connect 以 999-byte 緩衝組包', 'CPacketComposer PacketComposer(999)', 'CUDPClient.cpp'),
    ('可靠', 'bIsReliable → InSendQueue 排隊重傳；否則 SendTo 直送', 'm_pReliableSender->InSendQueue(PacketComposer, toAddr)', 'CUDPClient.cpp'),
    ('可靠', 'Ack 與重傳計時在 CReliableSender（檔案未隨附）', 'CReliableSender', 'CUDPClient.h'),
    ('可靠', 'RTT 基準＝GetBaseRTO', 'return m_pReliableSender->GetBaseRTO()', 'CUDPClient.cpp'),
    ('Peer', 'SetPeerID 門檻：usPeerID < PEERID_CLIENT 即拒', 'if( usPeerID < PEERID_CLIENT )', 'CUDPClient.cpp'),
    ('Peer', 'Send/Send_DPM 對端一律 PEERID_SERVER，From 寫本機 m_usPeerID', 'PacketComposer.SetToPeerID(PEERID_SERVER)', 'CUDPClient.cpp'),
    ('Peer', '本機身份先 PEERID_INVALID，之後由 SetPeerID 指派', 'm_usPeerID = PEERID_INVALID', 'CUDPClient.cpp'),
    ('Peer', 'peer map 以 PeerID 查 _PEER_INFO（地址）', 'm_pPeerMap->FindObj(usPeerID)', 'CUDPClient.cpp'),
    ('佇列', 'GetSysPacket 由 m_pSysBuffer 取系統包，與遊戲包分流', 'm_pSysBuffer->GetAndRmoveListHead', 'CUDPClient.cpp'),
    ('佇列', 'GetPacket 經 CReceiver，可注入延遲模擬時間', 'm_pReceiver->GetPacket(PacketDecomposer, m_dwDelaySimulateTime', 'CUDPClient.cpp'),
    ('回傳值', 'Send/Send_DPM：0＝送出/入列、-1＝送端失敗、-2＝無對端', 'return -2;', 'CUDPClient.cpp'),
    ('頭欄位', '20-byte 頭：PacketType 在 +6、PacketID 在 +8，各 ^m_Key2', 'PacketType ( Normal, Reliable, Ack )', 'CUDPPacketCoder.cpp'),
    ('頭欄位', '本層無重排：頭與 body 都是逐欄/逐段 XOR 固定鍵', 'pBuffer[0] = pBuffer[5]', 'CUDPPacketCoder.cpp'),
]

TYPES = [
    ('Normal', 'CUDPPacketCoder.h/.cpp', '不可靠直送的包（PacketType 欄寫入值）'),
    ('Reliable', 'CUDPPacketCoder.h/.cpp', '入 InSendQueue 排隊重傳'),
    ('Ack', 'CUDPPacketCoder.h/.cpp', '確認包（回路在 CReliableSender，佚失）'),
    ('DPM', 'CUDPClient.cpp', 'PACKET_TYPE_DPM：雙包法的重複包'),
    ('CONN', 'CUDPClient.cpp', 'PACKET_TYPE_CONN：Connect 時的握手包'),
]


class DPMSender:
    """Arithmetic model of CUDPClient::Send_DPM + GenDPMPacketID. A call transmits the
    previous packet together with the new one; the receiver keeps the first copy per ID."""

    def __init__(self):
        self.pid = 0
        self.prev = (0, b'')  # Initialize pre-builds packet 0; it is never processed

    def gen(self):
        self.pid += 1
        if self.pid > 65534:
            self.pid = 1
        return self.pid

    def send(self, body: bytes):
        pid = self.gen()
        self.prev, sent = (pid, body), self.prev
        return (sent, (pid, body))  # (previous, current) both leave in this call


class DPMReceiver:
    def __init__(self):
        self.seen = set()
        self.delivered = []

    def accept(self, call):
        for pid, body in call:
            if pid == 0 or pid in self.seen:
                continue
            self.seen.add(pid)
            self.delivered.append((pid, body))


def run(check: bool, export: bool):
    texts = {name: artifact(name) for name in DIGESTS}

    for area, claim, needle, src in FACTS:
        require(needle in texts[src], f'UDP evidence missing ({src}): {needle}')

    # the audited TW binary carries no matching symbols — the old_source stack is its own
    from client import source

    blob = '\n'.join(source())
    require('SendDPMTo' not in blob and 'GetBaseRTO' not in blob, 'TW binary unexpectedly names CReliableSender')

    with exports(export, {
        'udp-client-facts': 'area claim source',
        'udp-packet-types': 'name source note',
    }) as record:
        for area, claim, needle, src in FACTS:
            record('udp-client-facts', area, claim, src)
        for name, src, note in TYPES:
            record('udp-packet-types', name, src, note)

    lines = [
        '# CUDPClient：UDP 可靠層與 DPM 雙包法',
        '',
        '[Packet 三層](../packet.md) · [UDP 線上格式](packet-wire.md) · [打洞與 Peer](../peer.md) · [工具](../../tools/audit/udp_client.py)',
        '',
        '`old_sourcefile/CUDPClient.h/.cpp`（cp949，SHA 鎖定）是[20-byte UDP 頭](packet-wire.md)那一層**連線另一端**的連線器。',
        '受審版 `FreeStyleU_DEVM.exe.c` 沒有 `SendDPMTo`／`GetBaseRTO` 等符號——本頁證據全部來自 `old_sourcefile`，',
        '依賴檔 `Packet.h`、`CReceiver.h`、`CReliableSender.h`、`CPeerMap`、`CListBuffer`、`CLurkerTimer` **未隨附**，',
        '因此重傳計時、Ack 格式與 datagram 排列不可還原；下列每句都可回查原檔。',
        '',
        '## 送出的三條路',
        '',
    ]
    lines += table('入口', '用途', '行為')
    for a, b, c in (
        ('`SendTo(…, bIsReliable)`', '對任意地址', '可靠 → `InSendQueue` 排隊重傳；不可靠 → `SendTo` 直送'),
        ('`Send(…, bIsReliable)`', '對 Server（`PEERID_SERVER`）', '先寫 From＝`m_usPeerID`、To＝`PEERID_SERVER`，再走同上兩路'),
        ('`Send_DPM(…)`', '**只由客戶端送向 Host**', '雙包法（下節），每包帶遞增 PacketID'),
    ):
        lines.append(row(a, b, c))
    lines += [
        '',
        '回傳值：`0`＝送出/入列、`-1`＝送端失敗、`-2`＝peer map 無對端。`Connect(szIPAddr, usPort)` 以 999-byte 緩衝組',
        '`PACKET_TYPE_CONN` 包直送對端（不可靠）。',
        '',
        '## DPM：Double Packet Method',
        '',
        '`Send_DPM` 每次把**前一包**（`m_DPMPacketComposer`）與**本包**一起交給 `SendDPMTo`；成功才把本包存為新的「前一包」。',
        '於是每個包都隨後一包再送一次；收端按 PacketID 去重（0 號只備好、**不處理**，Initialize 時預建）。ID 由',
        '`GenDPMPacketID()` 遞增：`1 → 65534 → 1` 迴圈，**永遠不用 0 號當資料包**。',
        '',
        '```text',
        'send(pkt1) → (pkt0, pkt1)    ← pkt0 為保留號，不處理',
        'send(pkt2) → (pkt1, pkt2)',
        'send(pkt3) → (pkt2, pkt3)',
        'send(pkt4) → (pkt3, pkt4)    ← 每包都留有兩次傳輸機會',
        '```',
        '',
        '性質（`test_packet.py` 的 DPMModel 測試以 ID 運算驗證）：任一次傳送全失＝零損包；**連續兩次全失**才會掉',
        '當中那包；去重以首次見到的 ID 為準。兩包在同一 datagram 或兩個 datagram 由 `SendDPMTo` 決定——實作在',
        '佚失檔，**不可還原**；能說的只是「前包隨本包同批送出」。',
        '',
        '## PacketType 詞彙',
        '',
    ]
    lines += table('值', '出處', '含義')
    for name, src, note in TYPES:
        lines.append(row(name, src, note))
    lines += [
        '',
        '數值**未知**：`PACKET_TYPE_*` 定義在佚失的 `Packet.h`。[20-byte 頭](packet-wire.md#udp20-byte-頭固定金鑰)的',
        '`PacketType`（+6）與 `PacketID`（+8）同 ^`m_Key2`；`PacketID` 就是 DPM 的遞增序號。',
        '',
        '## Peer 模型與系統佇列',
        '',
        '* PeerID 空間：`PEERID_INVALID`（初始）、`PEERID_SERVER`、`PEERID_CLIENT`（可指派的下限）——`SetPeerID` 對',
        '  `< PEERID_CLIENT` 一律拒絕，指派後同時登錄 peer map 的 Server 地址。',
        '* `_PEER_INFO`＝`{ usPeerID, PeerAddress }`；`InsertPeer/DeletePeer/GetPeerAddr` 管理。',
        '* 系統包走 `m_pSysBuffer`（`GetSysPacket`），與 `GetPacket` 的遊戲包分流；`GetPacket` 可注入',
        '  `m_dwDelaySimulateTime` 模擬延遲。`GetRoundTripTime()`＝`GetBaseRTO()`。',
        '',
        '## 限制',
        '',
        '* 只讀 4 份存活檔案；`CPacketComposer`/`CPacketDecomposer` 的組包細節在佚失的 `Packet.h`。',
        '* `CReliableSender` 的重傳間隔、Ack 負載、逾時放棄條件、DPM 收端去重的實作都不在。',
        '* 受審版無對應符號，本頁不把 `old_sourcefile` 行為套到臺版客戶端；20-byte XOR 層才兩版互為鏡像。',
        '* 「雙包」的線上排列（同 datagram 或分送）不可還原；本頁只斷言同批送出與 ID 去重的帳。',
    ]

    publish('udp-client.md', lines, check)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true', help='Compare Markdown instead of replacing files')
    cli.add_argument('--export', action='store_true', help='Write local evidence TSV to .cache/audit')
    args = cli.parse_args()
    run(args.check, args.export)
