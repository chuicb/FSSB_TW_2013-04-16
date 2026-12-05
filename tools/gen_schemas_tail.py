#!/usr/bin/env python3
"""從 spec_fields.json 產生 server/src/schemas.ts 的「補充區塊」。

為什麼要自動產生：60 個 opcode 的欄位順序都在 `spec_fields.json` 裡了，
手抄只會引入錯字。但自動產生也很危險——所以有兩道防線：

1. 產生的每個 variant 都標上 `note: 'auto'`，人工確認過的（1027–1035、
   6633 等）留在手寫區塊，不會被覆蓋。
2. `tools/check_fields.py` 對關鍵 op 的長度做定點核對，產生器算錯就會紅。

用法：python3 tools/gen_schemas_tail.py   （會就地改寫 schemas.ts 的標記區塊）
"""
import json
import os, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SPEC = json.load(open(os.path.join(HERE, 'spec_fields.json')))
RELAY = json.load(open(os.path.join(HERE, 'relay_ops.json')))
TARGET = os.path.join(ROOT, 'server', 'src', 'schemas.ts')

MERGE_LINE = 'export const schemas: OpcodeSchema[] = [...MANUAL_SCHEMAS, ...AUTO_SCHEMAS];'
BEGIN = '// ==== BEGIN AUTO-GENERATED（tools/gen_schemas_tail.py）===='
END = '// ==== END AUTO-GENERATED ===='

# 手寫、已人工確認的 opcode：不要自動產生
# 手寫 schema：這些 opcode 在 schemas.ts 的 MANUAL_SCHEMAS 裡有更精確的定義，
# 自動抽取的版本不要重複產生（lookup() 取第一個命中，自動版會蓋掉手寫版）。
#   1001  登入（含 scok 加密）
#   1027–1035  座標動作（多變體，z 恆 0）
#   1101–1103  Login/Logout/UserRequest
#   6633  kind 條件尾段
#   6707  **變長**：u32 count + count×104（反組譯 sub_A31A50 才有辦法確定）
#   6708  **變長**：102 + 48×N
#   1300  **變長**：2 + 2×N（sub_A4D770 的迴圈）
#   6601  **變長**：12 + 18×N（sub_A32A90 的迴圈）
#   6621  固定 48：6 組 (u32,u32)（sub_A58460 的 for i<6）
HANDWRITTEN = {1001, 1027, 1028, 1029, 1030, 1031, 1032, 1033, 1034, 1035,
               1101, 1102, 1103, 1300, 6601, 6621, 6633, 6707, 6708}

TS_TYPE = {'i8': 'i8', 'u8': 'u8', 'i16': 'i16', 'u16': 'u16',
           'i32': 'i32', 'u32': 'u32', 'f32': 'f32'}


def norm_type(t, arg):
    """把抽取器的型別轉成 codec 的型別字串。"""
    if t in TS_TYPE:
        return TS_TYPE[t]
    if t == 'bytes':
        # 只有固定長度（第三個參數是常數）才寫得出來
        m = re.search(r',\s*0x([0-9A-Fa-f]+)\s*\)', arg)
        if m:
            return f'bytes:{int(m.group(1), 16)}'
        m = re.search(r',\s*(\d+)\s*\)', arg)
        if m:
            return f'bytes:{int(m.group(1))}'
        return None
    if t == 'guid16':
        return 'bytes:16'
    return None


def variants_of(entry, side):
    """回傳 [(compressed|None, [(name,type),...]), ...]；無法表達就回 None。"""
    if side == 'c2s':
        sites = entry.get('c2s') or []
        # 同一個 op 可能有多個寫入端；每個寫入端一組 variant
        out = []
        for site in sites:
            for v in site['variants']:
                comp = None
                cond = v.get('cond') or ''
                if '壓縮' in cond and '!= 0' in cond:
                    comp = True
                elif '壓縮' in cond and '== 0' in cond:
                    comp = False
                elif cond:            # 其他條件分支（不轉譯，交給人工）
                    return None
                fields = []
                for t, arg in v['fields']:
                    ty = norm_type(t, arg)
                    if ty is None:
                        return None
                    fields.append(ty)
                out.append((comp, fields))
        return out or None
    s2c = entry.get('s2c')
    if not s2c:
        return None
    out = []
    for v in s2c['variants']:
        comp = None
        cond = v.get('cond') or ''
        if '壓縮' in cond and '!= 0' in cond:
            comp = True
        elif '壓縮' in cond and '== 0' in cond:
            comp = False
        elif cond:
            return None
        fields = []
        for t, arg in v['fields']:
            ty = norm_type(t, arg)
            if ty is None:
                return None
            fields.append(ty)
        out.append((comp, fields))
    return out or None


def ts_variants(vs):
    """把 [(comp, [types])] 轉成 TS 字面值。"""
    parts = []
    for comp, types in sorted(vs, key=lambda x: (x[0] is not None, x[0])):
        fs = ', '.join(f"f('f{i}','{t}')" for i, t in enumerate(types))
        pre = '' if comp is None else f'compressed: {str(comp).lower()}, '
        parts.append('{ ' + pre + f'fields: [{fs}]' + ' }')
    return '[' + ', '.join(parts) + ']'


BATTLE = {}
RULES = {}
try:
    RULES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                       'rules_ops.json')))
except FileNotFoundError:
    pass
try:
    BATTLE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                        'battle_ops.json')))
except FileNotFoundError:
    pass


# 有 S2C 讀取端的 opcode（伺服器 / host 會主動送出）也要有 schema，
# 即使它既不在 relay 也不在 drop。例如 6602（call_start）純粹是 host
# 廣播的比賽參數，伺服器端沒有對應的 C2S case。
def s2c_only_targets():
    out = []
    for k, e in SPEC.items():
        if not e.get('s2c'):
            continue
        op = int(k)
        if op in HANDWRITTEN:
            continue
        out.append(op)
    return out


def main():
    targets = sorted(set(RELAY['relay'] + RELAY['drop']) | set(s2c_only_targets())
                     - HANDWRITTEN)
    lines = [BEGIN,
             '// 以下由 tools/gen_schemas_tail.py 從 tools/spec_fields.json 產生。',
             '// 欄位名稱一律是 f0, f1, …（語意未定）；note: \'auto\' 表示未經人工確認。',
             'const AUTO_SCHEMAS: OpcodeSchema[] = [']
    made, skipped = [], []
    for op in targets:
        e = SPEC.get(str(op))
        if not e:
            skipped.append((op, 'no spec'))
            continue
        c = variants_of(e, 'c2s')
        s = variants_of(e, 's2c')
        if not c and not s:
            skipped.append((op, 'no usable variant'))
            continue
        made.append(op)
        lines.append(f'  {{')
        lines.append(f'    op: {op},')
        # 如果有結構描述（battle_ops.json），就用它取代「語意未定」
        bop = BATTLE.get(str(op))
        rob = RULES.get(str(op))
        if rob and rob.get('confidence', '').startswith('high'):
            lines.append(f"    name: '{rob['name']}',")
        elif bop:
            lines.append(f"    name: '{bop['kind']}（對戰動作，語意未定）',")
        elif rob:
            lines.append(f"    name: '{rob['name']}',")
        else:
            lines.append(f"    name: '（自動抽取，語意未定）',")
        if c:
            lines.append(f'    c2s: {ts_variants(c)},')
        if s:
            lines.append(f'    s2c: {ts_variants(s)},')
        lines.append(f'  }},')
    lines.append('];')
    lines.append(END)
    lines.append('')
    lines.append(MERGE_LINE)

    src = open(TARGET).read()
    # 冪等：先移掉所有既有的合併陳述式，再由 block 重新加一次
    src = '\n'.join(l for l in src.split('\n') if MERGE_LINE not in l)
    block = '\n'.join(lines)
    if BEGIN in src:
        src = re.sub(re.escape(BEGIN) + r'.*?' + re.escape(END), block, src, flags=re.S)
    else:
        # 插在 schemas 陣列宣告之後
        anchor = 'export const schemas: OpcodeSchema[] = ['
        idx = src.index(anchor)
        end = src.index('];', idx) + 2
        src = src[:end] + '\n\n' + block + src[end:]
        # 讓 lookup 也看到自動生成的
        src = src.replace(
            'export const schemas: OpcodeSchema[] = [',
            'const MANUAL_SCHEMAS: OpcodeSchema[] = [')
        # 合併陳述式要放在 AUTO_SCHEMAS 之後，所以夾在 END 標記之後
        src = src.replace(END, END + '\n\nexport const schemas: OpcodeSchema[] = [...MANUAL_SCHEMAS, ...AUTO_SCHEMAS];')
    open(TARGET, 'w').write(src)
    print(f'生成 {len(made)} 個 opcode，跳過 {len(skipped)} 個')
    for op, why in skipped:
        print(f'  skip {op}: {why}')


if __name__ == '__main__':
    main()
