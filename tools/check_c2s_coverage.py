#!/usr/bin/env python3
"""確認**客戶端會送的每個 C2S opcode，伺服器都有 handler**。

這是最容易退化的一種錯誤：新增／修改 opcode 表時漏掉一個，伺服器就會
靜默丟棄那個封包，客戶端卡住卻沒有任何錯誤訊息。

判準來自 `tools/c2s_map.json`（由 `gen_c2s_map.py` 用 `sub_A1A8D0`
轉送器的呼叫點掃出來），不是人工清單。
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def main():
    m = json.load(open(os.path.join(HERE, 'c2s_map.json')))
    client_ops = sorted(int(o) for o in m if m[o]['to_server'])
    if not client_ops:
        print('✗ c2s_map.json 沒有任何 opcode —— 掃描失效了')
        return 1

    js = '''
import('./server/src/handlers.ts').then((h) => {
  console.log(JSON.stringify([...h.dispatch.keys()]));
});
'''
    r = subprocess.run(['node', '--experimental-strip-types', '-e', js],
                       cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[:2000])
        return 1
    have = set(json.loads(r.stdout))

    missing = [o for o in client_ops if o not in have]
    print(f'客戶端會送的 C2S opcode: {len(client_ops)} 個')
    print(f'伺服器已掛 handler     : {len(client_ops) - len(missing)}')
    if missing:
        print(f'✗ **沒有 handler**: {missing}')
        print('  這些封包會被靜默丟棄，客戶端會卡住。')
        return 1
    print('✓ 全部都有 handler，沒有靜默丟棄')

    # 反過來也要確認：`no_case_anywhere` 裡「客戶端會送」的那些，
    # 必須全部列在 gap_ops.json 裡。否則就是有缺口被漏記。
    un = json.load(open(os.path.join(HERE, 'unrouted_ops.json')))
    gap = set(int(k) for k in
              json.load(open(os.path.join(HERE, 'gap_ops.json')))['gap'])
    no_case = set(un['no_case_anywhere'])
    sends = set(client_ops)

    undocumented = sorted((no_case & sends) - gap)
    if undocumented:
        print(f'✗ 客戶端會送、伺服器無 case，但沒記在 gap_ops.json: {undocumented}')
        return 1

    dead = sorted(no_case - sends - gap)
    print(f'  「伺服器無 case」共 {len(no_case)} 個：'
          f'{len(no_case & sends)} 個已補（gap_ops.json），'
          f'{len(dead)} 個客戶端也不會送（死碼）')
    return 0


if __name__ == '__main__':
    sys.exit(main())
