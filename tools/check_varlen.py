#!/usr/bin/env python3
"""找出「抽取器判成固定長度、但讀取端其實有迴圈」的 opcode。

## 為什麼需要

6707 就是這樣被漏掉的：抽取器看 handler 本體只數到「u32 + 27 個欄位」，
判成固定 108 bytes。實際讀 handler：

    sub_C6F1A0(a2, &v7);          // u32 count
    for ( i = 0; i < v7; ++i )    // ← 這個迴圈才是重點
    {
      sub_C6F260(a2, &v5);
      sub_C6F1A0(a2, &v8);
      24 × sub_C6F2C0(a2, ...);
    }

所以判準是：**handler 裡同時有 (a) 一個讀取呼叫 與 (b) 一個 for/while
迴圈，且該讀取呼叫出現在迴圈內**。這時長度一定是變長。

`check_sizes.read_bytes()` 會回多個候選（例如 6707 回 [4,104,4,108,108,104]），
有多個候選就是在提示這件事 —— 但那份資料沒有說明「哪些是變長」。

這支檢查器補上「明確判定」，並比對 schema 是否已經標成 repeat。
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# 讀取用的包裝函式（C6F140/C6F0E0 取 1~2 bytes、C6F1A0/C6F260 取 4、C6F2C0 取 f32）
READERS = re.compile(r'sub_C6F(?:0E0|140|1A0|260|2C0|320|680|8C0)\s*\(')
LOOP_START = re.compile(r'\b(for|while|do)\s*\(')
# 這些 opcode 的「變長」已經在手寫 schema 裡用 repeat / bytes:name 表達。
# 清單要跟著 schemas.ts 走 —— 新增 repeat schema 時順手加進來。
KNOWN_HANDLED = {
    1101: 'bytes:nameLen',
    1103: 'repeat + bytes:nameLen',
    1300: 'repeat（2 + 2×N）',
    6601: 'repeat（12 + 18×N）',
    6621: '固定 48（for i<6 但次數寫死）',
    6633: 'tailIf',
    6707: 'repeat（4 + 104×N）',
    6708: 'repeat（102 + 48×N）',
}


def handler_body(lines, idx, fn_addr):
    """取出某個函式本體的 [start, end) 行號。"""
    start = idx[fn_addr]
    for i in range(start, min(start + 4000, len(lines))):
        if lines[i].startswith('}'):
            return start, i + 1
    return start, start


def build_index(lines):
    idx = {}
    for i, ln in enumerate(lines):
        m = re.match(r'//----- \(([0-9A-F]{8})\)', ln)
        if m:
            idx[m.group(1)] = i
    return idx


def has_reader_in_loop(body):
    """回傳 (是否有讀取呼叫在迴圈內, 讀取次數, 迴圈數)。"""
    depth = 0
    in_loop = 0          # >0 表示目前在迴圈內
    hits = []            # (行號, 是否在迴圈內)
    loop_stack = []
    loops = 0
    for k, ln in enumerate(body):
        if LOOP_START.search(ln):
            loops += 1
        # 用大括號深度近似判斷是否在迴圈內：記錄迴圈起始的深度
        if LOOP_START.search(ln):
            loop_stack.append(depth + ln.count('{'))
        depth += ln.count('{') - ln.count('}')
        while loop_stack and depth < loop_stack[-1]:
            loop_stack.pop()
        if READERS.search(ln):
            hits.append((k, bool(loop_stack)))
    return any(inside for _, inside in hits), len(hits), loops


def main():
    src = os.path.join(ROOT, 'FreeStyleU_DEVM.exe.c')
    lines = open(src, errors='replace').read().splitlines()
    idx = build_index(lines)
    spec = json.load(open(os.path.join(HERE, 'spec_fields.json')))
    schemas_ts = open(os.path.join(ROOT, 'server', 'src', 'schemas.ts')).read()

    checked = bad = 0
    findings = []
    for op in sorted(spec, key=int):
        e = spec[op]
        s2c = e.get('s2c')
        if not s2c:
            continue
        h = s2c['handler'] or ''
        if not h.startswith('sub_'):
            continue
        addr = h[4:].upper().rjust(8, '0')
        if addr not in idx:
            continue
        a, b = handler_body(lines, idx, addr)
        body = lines[a:b]
        has_loop_read, nread, nloops = has_reader_in_loop(body)
        if not has_loop_read:
            continue
        # 有多 variant 的（條件分支）不算「迴圈變長」
        if len(s2c.get('variants', [])) > 1:
            continue
        checked += 1
        # 已經在 schema 裡表達過的（repeat / bytes:name / tailIf）
        opn = int(op)
        if opn in KNOWN_HANDLED:
            continue
        if f'op: {op},' in schemas_ts:
            blk = schemas_ts.split(f'op: {op},', 1)[1][:800]
            if 'repeat' in blk or 'tailIf' in blk:
                continue
        bad += 1
        findings.append((op, h, nread, nloops,
                         sum({'u8':1,'u16':2,'u32':4,'f32':4}.get(t,0)
                             for t,_ in s2c['variants'][0]['fields'])))

    print(f'讀取端有「迴圈內讀取」的 opcode: {checked} 個有檢查')
    if findings:
        print(f'✗ {len(findings)} 個疑似變長但 schema 沒標 repeat：')
        for op, h, nr, nl, sz in findings:
            print(f'    op {op} ({h}): 讀取 {nr} 次、{nl} 個迴圈、抽取器認為固定 {sz} bytes')
        return 1
    print('✓ 沒有漏掉的迴圈型變長')
    return 0


if __name__ == '__main__':
    sys.exit(main())
