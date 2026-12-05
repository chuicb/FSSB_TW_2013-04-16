#!/usr/bin/env python3
"""確認**每個有 S2C 讀取端的 opcode 都有 schema**。

為什麼需要：伺服器（或 host 客戶端）會主動送出這些封包。如果伺服器
沒有欄位表，`relayAuto()` 只能原樣轉發或 skip，無法重組、也無法驗證長度。

這批原本被漏掉，因為 `gen_schemas_tail.py` 只挑 `relay + drop` 的 opcode
—— 像 6602（call_start，host 廣播的比賽參數）這種「純 S2C、伺服器端沒有
C2S case」的就被跳過了。修好之後 schema 從 81 增到 123。
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def main():
    spec = json.load(open(os.path.join(HERE, 'spec_fields.json')))
    want = sorted(int(k) for k, e in spec.items()
                  if (e.get('s2c') or {}).get('variants'))
    if not want:
        print('✗ spec_fields.json 沒有任何 S2C variant —— 抽取失效了')
        return 1

    js = '''
import('./server/src/schemas.ts').then((m) => {
  console.log(JSON.stringify(m.schemas.map((s) => s.op)));
});
'''
    r = subprocess.run(['node', '--experimental-strip-types', '-e', js],
                       cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[:2000])
        return 1
    have = set(json.loads(r.stdout))

    missing = [o for o in want if o not in have]
    print(f'有 S2C 讀取端的 opcode: {len(want)} 個')
    print(f'伺服器有 schema        : {len(want) - len(missing)}')
    if missing:
        print(f'✗ 缺 schema: {missing}')
        return 1
    print('✓ 全部都有 schema')
    return 0


if __name__ == '__main__':
    sys.exit(main())
