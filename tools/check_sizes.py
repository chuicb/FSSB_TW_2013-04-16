#!/usr/bin/env python3
"""用**真實組語**驗證欄位長度——不依賴 Hex-Rays 的文字。

## 為什麼需要這個

`gen_spec.py` 解析的是 Hex-Rays 的輸出。Hex-Rays 會做型別最佳化，把
「同一個 slot 被 memcpy 多次」寫成陣列索引，例如：

    unsigned __int16 v8[4];
    sub_C6F140(a1, v8);      // memcpy(&v8, src, 2)
    a6[2] = f(v8[0]);
    *a7   = f(v8[2]);        // v8[2] 其實是「同一 slot 被寫第 3 次」

實測（`tools/disasm_va.py 0xC6F140`）顯示 `sub_C6F140` 是
`memcpy(a2, src, 2)`——**一次呼叫只寫 `a2[0]` 這 2 bytes**，不會寫 `a2[1]`。
所以「陣列索引」不代表多次讀取，那個索引是同一塊暫存被重複使用。

## 做法

數 handler 函式裡每個 `sub_C6Fxxx` 讀取函式的 `call` 次數，換算成 bytes，
再跟 `spec_fields.json` 的抽取結果比對。這是**獨立的第二來源**。

用法：python3 tools/check_sizes.py [--verbose]
"""
import json, os, struct, sys
import capstone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXE = os.path.join(ROOT, 'FreeStyleU_DEVM.exe')
CFILE = os.path.join(ROOT, 'FreeStyleU_DEVM.exe.c')

# 讀取函式 → 每次呼叫的 byte 數（由 tools/disasm_va.py 確認是 memcpy）
READ = {
    '00C6F0E0': 1,   # u8
    '00C6F140': 2,   # u16
    '00C6F1A0': 4,   # u32
    '00C6F200': 4,   # u32
    '00C6F260': 4,   # u32
    '00C6F2C0': 4,   # f32（讀取端；寫入端同名另有語意）
    '00C6F080': 0,   # bytes，長度由參數給，另行處理
    '00C6F3B0': 16,  # guid16
    '00C6F320': 1,   # i8
}
# 寫入函式 → 每次呼叫的 byte 數（同樣由 disasm_va 確認：
# byte ptr = 1、word ptr = 2、dword ptr = 4；sub_C6F880 寫 f32 的 4 bytes）
WRITE = {
    '00C6F530': 0,   # bytes，長度由參數給 → 變長，跳過
    '00C6F580': 2,   # u16
    '00C6F5C0': 2,   # i16
    '00C6F600': 2,   # i16
    '00C6F640': 1,   # i8
    '00C6F680': 1,   # i8 / u8
    '00C6F6C0': 4,   # u32
    '00C6F700': 4,   # u32
    '00C6F740': 4,   # i32
    '00C6F780': 4,   # i32
    '00C6F7C0': 4,   # u32
    '00C6F800': 4,   # i32
    '00C6F840': 4,   # f32
    '00C6F880': 4,   # f32
    '00C6F8C0': 1,   # i8
}
SKIP = {'00C6EFF0', '00C6F3E0', '00C6F460'}   # composer 的 ctor/dtor，不是欄位讀取


def load_pe():
    data = open(EXE, 'rb').read()
    pe = struct.unpack_from('<I', data, 0x3c)[0]
    nsec = struct.unpack_from('<H', data, pe + 6)[0]
    optsz = struct.unpack_from('<H', data, pe + 20)[0]
    base = struct.unpack_from('<I', data, pe + 24 + 28)[0]
    sec = pe + 24 + optsz
    out = []
    for i in range(nsec):
        off = sec + i * 40
        vsz, va, rsz, roff = struct.unpack_from('<IIII', data, off + 8)
        out.append((base + va, vsz, roff, rsz))
    return data, out


DATA, SECTIONS = load_pe()
SYMS = {}
for ln in open(CFILE, encoding='utf-8', errors='replace'):
    if ln.startswith('//----- ('):
        SYMS[int(ln[9:17], 16)] = ln[9:17]


def code_at(va, n=0x2000):
    for sva, vsz, roff, rsz in SECTIONS:
        if sva <= va < sva + max(vsz, rsz):
            d = va - sva
            return DATA[roff + d: roff + min(d + n, rsz)]
    return None


def read_bytes(va, table=None):
    """handler 的每個「線性區段」讀取量（bytes）。

    回傳 list：沒有 if/else 的函式只有一個元素；有壓縮開/關兩支的會有兩個
    （依位址排序，通常 [壓縮開, 壓縮關] 或反之）。

    做法：組語裡把 `jmp` 視為區段結束、`jne`/`je` 之類的條件跳躍視為
    「下一段開始」。這樣剛好切出 if / else 兩支，不會把兩支加總。
    遇到變長的 `sub_C6F080` 就整段標成 None。
    """
    code = code_at(va)
    if not code:
        return None
    table = table or READ
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    # 先整段線性反組譯，記下「條件跳躍目標」——那是 if / else 的分界。
    insns = []
    for ins in md.disasm(code, va):
        insns.append(ins)
        if ins.mnemonic == 'ret':
            break
    COND = ('jne', 'je', 'jz', 'jnz', 'jg', 'jl', 'jge', 'jle', 'ja', 'jb',
            'jae', 'jbe', 'js', 'jns')
    targets = set()
    for ins in insns:
        if ins.mnemonic in COND and ins.op_str.strip().startswith('0x'):
            targets.add(int(ins.op_str.strip(), 16))

    # 切段：起始點 = 第一個指令、每個條件跳躍目標、每個無條件 jmp 之後
    segs = []
    cur = {}
    var = False
    for i, ins in enumerate(insns):
        if i > 0 and (ins.address in targets or prev_jmp):
            if cur:
                segs.append((cur, var))
            cur, var = {}, False
        prev_jmp = False
        m = ins.mnemonic
        if m == 'call' and ins.op_str.strip().startswith('0x'):
            t = int(ins.op_str.strip(), 16)
            name = f'{t:08X}'
            if name in SKIP:
                continue
            # 位址格式統一成 8 碼大寫（capstone 的 op_str 可能是 0xc6f680）
            name = f'{t:08X}'
            if name in table:
                if table[name] == 0:
                    var = True
                else:
                    cur[name] = cur.get(name, 0) + 1
            continue
        if m == 'jmp':
            prev_jmp = True
    if cur:
        segs.append((cur, var))
    if not segs:
        return None
    # 條件跳躍切出來的區段是「同一支的片段」（例如 `if (a) ... else ...` 會被
    # 切成三段：共用前綴 + if 支 + else 支）。所以要看**累積和**：
    #   共用前綴 + if 支   = 壓縮開總量
    #   共用前綴 + else 支 = 壓縮關總量
    # 也就是取「所有前綴和」當候選值，比對時只要命中任一個就算對。
    # 候選值要涵蓋兩種情形：
    #   - 共用前綴 + 某支（累積和）：`if (flag) {...} else {...}` 的典型形態
    #   - 單一區段（自己就是完整的一支）：else 支不接在共用前綴後面
    # 每段除了「整段總量」，還要記下「只算 1-byte 讀取」的部分：
    # `sub_A1B370` 的共用前綴是 3×u8、之後才依旗標分兩支（3×u16 / 3×f32），
    # 所以壓縮關的總量是「共用前綴的 u8」+「else 支的 f32」= 3 + 12 = 15，
    # 而不是整段 9 + 12。
    prefix_u8 = []
    sizes = []
    for calls, v in segs:
        if v:
            sizes.append(None)
            prefix_u8.append(0)
            continue
        sizes.append(sum(table[k] * c for k, c in calls.items()))
        prefix_u8.append(sum(table[k] * c for k, c in calls.items() if table[k] == 1))
    sizes = [x for x in sizes if x]      # 去掉 0（只有 composer 呼叫的段落）
    if not sizes:
        return []
    # 候選值：分支結構有很多種寫法，這裡保守地全部列出。
    #   1. 單一區段（函式本來就只有一支）
    #   2. 累積和（共用前綴 + 依序的分支）
    #   3. 第一段（共用前綴）+ 任一後續區段（if/else 的兩支）
    out = list(sizes)
    run = 0
    for n in sizes:
        run += n
        out.append(run)
    if len(sizes) > 1:
        for n in sizes[1:]:
            out.append(sizes[0] + n)
            out.append(prefix_u8[0] + n)    # 共用前綴只取 u8 的情形
    return out


def main():
    verbose = '--verbose' in sys.argv
    spec = json.load(open(os.path.join(HERE, 'spec_fields.json')))
    relay = json.load(open(os.path.join(HERE, 'relay_ops.json')))
    SZ = {'i8': 1, 'u8': 1, 'i16': 2, 'u16': 2, 'i32': 4, 'u32': 4, 'f32': 4}

    # 驗證範圍：所有「有實際讀取端」的 opcode。
    # 不能只挑 relay + drop —— 像 6602（call_start）這種純 S2C、伺服器端
    # 沒有 C2S case 的封包也有讀取端，長度一樣要驗。
    all_ops = set(relay['relay'] + relay['drop'])
    for k, e in spec.items():
        if (e.get('s2c') or {}).get('variants'):
            all_ops.add(int(k))

    checked = bad = skipped = 0
    for op in sorted(all_ops):
        e = spec.get(str(op))
        s2c = (e or {}).get('s2c')
        if not s2c:
            continue
        wants = read_bytes(int(s2c['handler'][4:], 16))
        if not wants:
            skipped += 1
            continue
        wants = [w for w in wants if w]
        if not wants:
            skipped += 1
            continue
        for v in s2c['variants']:
            got = 0
            ok = True
            for t, _ in v['fields']:
                if t not in SZ:
                    ok = False
                    break
                got += SZ[t]
            if not ok:
                continue
            checked += 1
            if got not in wants:
                bad += 1
                print(f'  ✗ op {op} S2C ({s2c["handler"]} {v["cond"]}): '
                      f'抽取={got} 組語區段={sorted(set(wants))}')
    # C2S：對每個寫入端組語驗證（用 WRITE 表）
    cchecked = cbad = cskip = 0
    for op in sorted(all_ops):
        e = spec.get(str(op)) or {}
        for site in e.get('c2s') or []:
            # site['func'] 形如 '00993AA0'（8 碼，沒有 sub_ 前綴）；
            # 也容忍 'sub_A22860' 這種帶前綴的寫法
            fn = site['func']
            # 若 sig 裡有 `→ sub_X`，代表這是委派寫入（真正的欄位在別處）
            # 例如 6708：sub_A15760 只是觸發點，欄位寫在 sub_A39B30。
            sig = site.get('sig') or ''
            deleg = None
            if '→' in sig:
                deleg = sig.rsplit('→', 1)[1].strip()
            fn = fn[4:] if fn.startswith('sub_') else fn
            target = deleg[4:] if (deleg or '').startswith('sub_') else (deleg or fn)
            target = target.rjust(8, '0')
            wants = read_bytes(int(target, 16), WRITE)
            if not wants:
                cskip += 1
                continue
            for v in site['variants']:
                got = 0
                ok = True
                for t, _ in v['fields']:
                    if t not in SZ:
                        ok = False
                        break
                    got += SZ[t]
                if not ok:
                    continue
                cchecked += 1
                if got not in wants and got != 0:
                    cbad += 1
                    print(f'  ✗ op {op} C2S ({site["func"]} {v["cond"]}): '
                          f'抽取={got} 組語={sorted(set(wants))}')

    total_bad = bad + cbad
    print(f'組語交叉驗證（S2C）: 檢查 {checked} 個 variant，{bad} 處不符'
          f'（{skipped} 個 op 因變長跳過）')
    print(f'組語交叉驗證（C2S）: 檢查 {cchecked} 個 variant，{cbad} 處不符'
          f'（{cskip} 個寫入端因變長跳過）')
    return 1 if total_bad else 0


if __name__ == '__main__':
    sys.exit(main())
