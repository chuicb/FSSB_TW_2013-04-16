#!/usr/bin/env python3
"""三方一致性：`spec_fields.json`（Python 抽取）↔ `schemas.ts`（TS 欄位表）
↔ `check_sizes.py`（真實組語）。

## 為什麼需要「預期例外」清單

三方對不上時有兩種可能：真的錯了，或是**某一方的表達能力有限**。
把後者明確列出來（附理由），才不會讓真正的錯誤混在雜訊裡。
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# op / side → 理由
EXPECTED = {
    (1103, 's2c'): 'S2C 含 bytes[nameLen] 變長欄位，Python 端只算到前 4 bytes',
    (6633, 'c2s'): 'Python 端把 15 bytes 的 GUID 算成 0（bytes 沒帶長度），'
                   'TS 端用 bytes:15 正確表達為 2 / 19',
    (6633, 's2c'): '同上',
}

SZ = {'i8': 1, 'u8': 1, 'i16': 2, 'u16': 2, 'i32': 4, 'u32': 4, 'f32': 4}


def main():
    py = json.load(open(os.path.join(HERE, 'spec_fields.json')))
    # 用 node 把 TS 端的長度集合印成 JSON
    js = '''
import('./server/src/schemas.ts').then((sc) => {
  const out = {};
  for (const s of sc.schemas) {
    out[s.op] = {
      c2s: [...(sc.lengthSetsOf(s, 'c2s') || [])].sort((a, b) => a - b),
      s2c: [...(sc.lengthSetsOf(s, 's2c') || [])].sort((a, b) => a - b),
    };
  }
  console.log(JSON.stringify(out));
});
'''
    r = subprocess.run(
        ['node', '--experimental-strip-types', '-e', js],
        cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[:2000])
        return 1
    ts = json.loads(r.stdout)

    def fx(fields):
        return sum(SZ.get(t, 0) for t in fields)

    bad = expected = compared = 0
    for op in sorted(py, key=int):
        o = int(op)
        # JSON 往返後物件的鍵是**字串**，直接 `o not in ts` 會全部跳過
        # （這個 bug 曾讓本檢查變成「永遠 0 個不符」的空檢查）。
        if str(o) not in ts:
            continue
        e = py[op]
        for side in ('c2s', 's2c'):
            if side == 'c2s':
                src = (e.get('c2s') or [])
                pyS = sorted({fx([f[0] for f in v['fields']])
                              for x in src for v in x['variants']})
            else:
                src = (e.get('s2c') or {}).get('variants') or []
                pyS = sorted({fx([f[0] for f in v['fields']]) for v in src})
            scS = ts[str(o)][side]
            if not pyS or not scS:
                continue
            compared += 1
            if pyS == scS:
                continue
            if (o, side) in EXPECTED:
                expected += 1
                continue
            bad += 1
            print(f'  ✗ {o} {side}: Python={pyS} TS={scS}')

    # 護欄：一次比較都沒做 = 檢查失效（不是「全部通過」）
    if compared == 0:
        print('✗ 三方一致性檢查沒有比較到任何 op —— 檢查本身失效了')
        return 1

    print(f'三方一致性: 比較 {compared} 組，'
          f'{expected} 個預期例外（已列理由），{bad} 個真正的不同步')
    if expected:
        for (o, side), why in sorted(EXPECTED.items()):
            print(f'    例外 {o} {side}: {why}')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
