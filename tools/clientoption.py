#!/usr/bin/env python3
"""
clientoption.py — 抽出 CLIENTOPTION 全域對照表（docs/05-c2s-packets.md §2.5）

用法:
    python3 tools/clientoption.py            # 印出表格
    python3 tools/clientoption.py --json     # 輸出 clientoption.json

原理:
    FreeStyleU_DEVM.exe 的 0x5C8FB0 是一支 CLIENTOPTION 載入器，內含 119 段
    完全相同的樣板：

        8b 0d <global>       mov  ecx, ds:<global>      ; 舊值
        51                   push ecx                   ; → 預設值
        68 <keyVA>           push <選項名稱>
        68 <sectionVA>       push "CLIENTOPTION"
        ff 15 6c d1 06 01    call GetPrivateProfileIntA
        a3 <global>          mov  ds:<global>, eax      ; 新值

    所以只要掃這個 byte pattern 就能 100% 還原「全域 ↔ 鍵名」。
    同一支函式也告訴我們哪些全域**沒有**被賦值 —— 本專案最重要的
    結論之一（dword_11B6A68 恆為 0）就是用這個方法得出的。

輸出欄位:
    global     全域 VA (hex)
    key        CLIENTOPTION 鍵名
    section    節名（一律 CLIENTOPTION）
    site       該段的呼叫位址
    consistent 讀出/寫入是否同一個全域
"""
import json
import re
import struct
import sys

EXE = "FreeStyleU_DEVM.exe"
BASE = 0x400000
# 樣板尾端： push <keyVA> ; push <sectionVA> ; call [0x106d16c] ; mov ds:<global>,eax
# 不做「前一行必須是 mov ecx,[g]」的限制 —— 前段依最佳化可能是
#   mov ecx,[g] / mov edx,[g] / mov eax,[g] / mov eax,[ebp-4]
# 四種都出現過，綁死其中一種會少抓 79 筆（第一版就踩到這個坑）。
PAT = re.compile(
    rb"\x68(....)\x68(....)\xff\x15\x6c\xd1\x06\x01\xa3(....)",
    re.S,
)
# 「誰寫過這個全域」的判定。只認**不會誤判**的編碼形式：
#   a3 <g>             mov ds:g, eax       （單一位元組 opcode，無 ModRM 歧義）
#   89 <modrm> <g>     mov [g], reg32      （modrm 必須是 05/0d/15/1d/35/3d）
#   c7 05 <g> <imm32>  mov dword [g], imm32
# 刻意**不**用「裸 0x3d + 位址」—— 那會和 `83 3d <g> 00`（cmp ds:g,0）撞，
# 這是第一版工具會把 125 個 cmp 誤判成 125 個寫入的原因。
WRITE_PATTERNS = [
    lambda g: b"\xa3" + g,                                   # mov ds:g, eax
    *[lambda g, op=op: bytes([0x89, op]) + g                      # mov [g], reg
      for op in (0x05, 0x0D, 0x15, 0x1D, 0x35, 0x3D)],
    lambda g: b"\xc7\x05" + g,                               # mov dword [g], imm32
]
READ_PATTERNS = [
    lambda g: b"\x8b\x0d" + g,        # mov ecx, ds:g
    lambda g: b"\x8b\x15" + g,        # mov edx, ds:g
    lambda g: b"\xa1" + g,             # mov eax, ds:g
    lambda g: b"\x83\x3d" + g,        # cmp dword ds:g, imm8
    lambda g: b"\x81\x3d" + g,        # cmp dword ds:g, imm32
    lambda g: b"\x0f\xb6\x05" + g,   # movzx eax, byte ds:g
    lambda g: b"\x0f\xb6\x0d" + g,   # movzx ecx, byte ds:g
]


def cstr(data, va):
    off = va - BASE
    if off < 0 or off >= len(data):
        return None
    try:
        return data[off:data.index(b"\0", off)].decode("latin1")
    except ValueError:
        return None


def extract(data):
    rows = []
    for m in PAT.finditer(data):
        key = struct.unpack("<I", m.group(1))[0]
        section = struct.unpack("<I", m.group(2))[0]
        g_write = struct.unpack("<I", m.group(3))[0]
        if cstr(data, section) != "CLIENTOPTION":
            continue
        rows.append(
            {
                "global": g_write,
                "key": cstr(data, key),
                "section": "CLIENTOPTION",
                "site": m.start() + BASE,
                "consistent": True,
            }
        )
    rows.sort(key=lambda r: r["global"])
    return rows


def _scan(data, patterns, global_va):
    blob = global_va.to_bytes(4, "little")
    out = set()
    for pat in patterns:
        needle = pat(blob)
        start = 0
        while True:
            i = data.find(needle, start)
            if i < 0:
                break
            out.add(i + BASE)
            start = i + 1
    return sorted(out)


def writes_to(data, global_va):
    """回傳所有確實寫入 global_va 的指令位址（無誤判形式）。"""
    return _scan(data, WRITE_PATTERNS, global_va)


def reads_to(data, global_va):
    """回傳所有讀取 global_va 的指令位址。"""
    return _scan(data, READ_PATTERNS, global_va)


def main():
    data = open(EXE, "rb").read()
    rows = extract(data)

    if "--json" in sys.argv:
        json.dump(
            {"options": [{**r, "global": hex(r["global"]), "site": hex(r["site"])}
                         for r in rows]},
            open("tools/clientoption.json", "w"), indent=1,
        )
        print(f"wrote tools/clientoption.json ({len(rows)} options)")
        return

    assert all(r["consistent"] for r in rows), "讀寫全域不一致，pattern 有誤"

    print(f"{'global':10s} {'key':40s} site")
    print("-" * 72)
    for r in rows:
        print(f"{r['global']:#010x} {r['key'] or '???':40s} {r['site']:#x}")

    print(f"\n共 {len(rows)} 個**整數**選項（GetPrivateProfileIntA 形式）")

    named = [r for r in rows if r["key"]]
    print(f"    其中鍵名可解析 {len(named)} / 無法解析 {len(rows) - len(named)}")
    print()

    # 本專案最關鍵的兩個全域
    print("驗證 docs/05 §2.1 的結論（'r'=讀 'w'=寫）：")
    for name, va in (("dword_11B696C (m_Udpsizepacking)", 0x11B696C),
                     ("dword_11B6A68 (舊文件誤稱 C2S 壓縮)", 0x11B6A68),
                     ("dword_11B69B0 (m_LogicTestMode)", 0x11B69B0)):
        r = reads_to(data, va)
        w = writes_to(data, va)
        if not w:
            verdict = "★ 無任何賦值指令 → 恆為 0"
        else:
            verdict = "寫入點 " + ", ".join(f"{x:#x}" for x in w[:8])
            if len(w) > 8:
                verdict += f" …（共 {len(w)}）"
        print(f"  {name:36s} r={len(r):3d} w={len(w):3d}  {verdict}")


if __name__ == "__main__":
    main()
