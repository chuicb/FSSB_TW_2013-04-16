#!/usr/bin/env python3
"""mg_fields.py — 迷你遊戲 S2C handler 的欄位位移還原。

原理：`sub_C6E6A0` 系列讀取器（內部 `0xFE0CC4`，即 `CPacketDecomposer::Read`）
的每個呼叫點都是固定形狀：

    push  $size            ; 第 3 個引數：讀幾個 byte
    mov   -0x4(%ebp),%ecx  ; Src
    push  %ecx
    lea   -0xK(%ebp),%edx  ; 目的位址
    push  %edx
    call  0xFE0CC4
    add   $0xc,%esp
    mov   -0x4(%ebp),%eax
    add   $0xN,%eax        ; ← 游標推進（N 可能 > size，代表有 padding/跳過）
    mov   %eax,-0x4(%ebp)

所以游標初始 0，每次「讀 size、前進 N」。本工具直接重放這個序列，
算出每個讀取在 payload 內的絕對位移。

注意：`add $0xN` 是**位元組**加法（`Src` 是 `char *`），不是指標縮放。
`tools/walker.py` 對 `int *` 會有縮放問題，這裡不用它。

用法：
    python3 tools/mg_fields.py 0x00A64670
    python3 tools/mg_fields.py            # 全部 9200–9400
"""
import re
import subprocess
import sys

# 已由人工 (objdump) 逐一確認的固定長度；工具結果必須與此表一致。
EXPECT = {
    9230: 6, 9233: 12, 9235: 6, 9237: 6, 9239: 4, 9240: 4, 9242: 2,
    9250: 4, 9254: 4, 9256: 0, 9259: 12, 9263: 34, 9265: 4, 9267: 8,
    9269: 4, 9271: 8, 9273: 4, 9310: 4, 9311: 305, 9312: 1, 9313: 8,
    9314: 4, 9316: 4, 9317: 8, 9318: 16, 9322: 0, 9326: 4, 9327: 8,
    9330: 8, 9332: 12, 9334: 8, 9338: 8, 9346: 8, 9348: 4, 9350: 4,
    9351: 12,
}
VARIABLE = {9261: "4 + 27*count", 9352: "4 + 15*n + 8"}

EXE = "FreeStyleU_DEVM.exe"
READER = "fe0cc4"


def lines_of(start, size=0x1200):
    out = subprocess.run(
        ["objdump", "-d", f"--start-address={start}", f"--stop-address={start + size}", EXE],
        capture_output=True, text=True).stdout
    return [l for l in out.splitlines() if "\t" in l]


def parse(start):
    """回傳 (fields, note)。fields = [(offset, size, raw_arg)]。"""
    ls = lines_of(start)
    # 函式邊界：Hex-Rays 的 `//----- (ADDR)` 是最權威的，
    # 直接從 xr 輸出取「本函式行數」再定位到 objdump 的 `ret`。
    # 這裡用 objdump 的 ret 當界線（本群函式都只有一個出口）。
    cut = len(ls)
    for i, l in enumerate(ls):
        if re.search(r"\bret\b", l):
            cut = i
            break
    fields = []
    cur = 0
    i = 0
    while i < cut:
        l = ls[i]
        m = re.search(r"call\s+0x" + READER, l)
        if not m:
            i += 1
            continue
        # 往上找 push $size
        size = None
        for j in range(i - 1, max(-1, i - 7), -1):
            mm = re.search(r"push\s+\$0x([0-9a-f]+)", ls[j])
            if mm:
                size = int(mm.group(1), 16)
                break
        # 往下找 add $N,%eax 後存回 Src
        step = size if size is not None else 0
        for j in range(i + 1, min(cut, i + 8)):
            mm = re.search(r"add\s+\$0x([0-9a-f]+),%eax", ls[j])
            if mm:
                step = int(mm.group(1), 16)
                break
            mm = re.search(r"lea\s+0x([0-9a-f]+)\(%eax\),%eax", ls[j])
            if mm:
                step = int(mm.group(1), 16)
                break
            if "mov" in ls[j] and "%eax,-0x" in ls[j]:
                break
        fields.append((cur, size, step))
        cur += step
        i += 1
    return fields


def show(addr):
    f = parse(addr)
    if not f:
        print(f"  0x{addr:08X}: （無 Src 讀取 —— 純 UI/狀態操作，payload 未被消費）")
        return
    total = 0
    for off, size, step in f:
        gap = "" if step == size else f"  (+{step - (size or 0)} 跳過)"
        print(f"  {off:>4}  {size} B{'':<2}{gap}")
        total = off + step
    print(f"  => 共 {total} B")


def check():
    """工具結果 vs 人工確認表；不一致就回報（CI 用）。"""
    import json
    m = json.load(open("tools/map_A60CD0.json"))
    bad = 0
    for r in m:
        op = r[0]
        if not (isinstance(op, int) and 9200 <= op <= 9400 and r[2]):
            continue
        f = parse(int(r[2], 16))
        total = (f[-1][0] + f[-1][2]) if f else 0
        if op in VARIABLE:
            print(f"  {op:>4}  可變  {VARIABLE[op]}")
            continue
        exp = EXPECT.get(op)
        ok = "ok " if exp == total else "BAD"
        if exp != total:
            bad += 1
        print(f"  {op:>4}  {total:>4} B  預期 {exp}  {ok}")
    print("全部一致" if not bad else f"{bad} 個不一致")
    return bad


if __name__ == "__main__":
    if sys.argv[1:2] == ["--check"]:
        sys.exit(1 if check() else 0)
    if len(sys.argv) > 1:
        for a in sys.argv[1:]:
            print(f"=== {a}")
            show(int(a, 16))
    else:
        import json
        m = json.load(open("tools/map_A60CD0.json"))
        for r in m:
            if isinstance(r[0], int) and 9200 <= r[0] <= 9400 and r[2]:
                print(f"=== {r[0]} {r[2]}")
                show(int(r[2], 16))
