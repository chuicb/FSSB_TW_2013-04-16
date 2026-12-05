#!/usr/bin/env python3
"""定點核對：人工讀過原始碼的 op，逐項比對抽取器輸出。

這是 `gen_spec.py` 的護欄。抽取器是靜態分析 Hex-Rays 的輸出，會被
「陣列別名」「直接 return」「多個寫入端」這些寫法騙；單靠它自己驗證
自己沒有意義。所以這裡把**已經人工確認過**的長度寫死，抽取器一改動
就會被抓到。

每個期望值都附上判斷依據（原始碼位址或記憶體佈局）。

用法：python3 tools/check_fields.py
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
HERE = os.path.dirname(os.path.abspath(__file__))
d=json.load(open(os.path.join(HERE,'spec_fields.json')))
SZ={'i8':1,'u8':1,'i16':2,'u16':2,'i32':4,'u32':4,'f32':4}
def L(v): return sum(SZ.get(t, 15 if t=='bytes' else 0) for t,_ in v['fields'])
def sets(e,side):
    if side=='c2s':
        return sorted({L(v) for s in e.get('c2s',[]) for v in s['variants']})
    s=e.get('s2c')
    return sorted({L(v) for v in s['variants']}) if s else []

CASES = {
 1027: ('C2S[9,11,15,19] S2C[11,19]',
        '練習版 3 座標 9/15；對戰版 4 座標 11/19；讀取端 sub_A22860 4 座標 11/19'),
 1028: ('C2S[7,11] S2C[7,11]', '3 u8 + 2 座標（sub_A1B640 讀 2 個）'),
 1031: ('C2S[13,17,21] S2C[17,21]',
        '00993C60 一個 i32(13/17)；00A23920 兩個(17/21)；讀取端 17/21'),
 1032: ('C2S[2] S2C[2]', 'sub_A23EA0 讀 u8 + i8'),
 1033: ('C2S[7,13] S2C[7,13]', 'u8 + 3 座標（sub_A240E0）'),
 1034: ('C2S[10,16] S2C[10,16]', '3 u8 + 3 座標 + 尾 u8（sub_A1C7D0）'),
 1035: ('C2S[2] S2C[2]', 'sub_A1AFB0 讀 u8 + u8'),
 1001: ('C2S[9,15] S2C[9,15]', 'sub_A1B370 讀 3 u8 + 3 座標'),
 1000: ('C2S[20] S2C[20]',
        'sub_A4E430 組語實測：1×sub_C6F260(4) + 1×sub_C6F1A0(4) + 3×sub_C6F2C0(12) = 20。'
        'v13[1]=v2 是賦值不是讀取，v13[0] 才是唯一一次讀取'),
 1200: ('C2S[] S2C[40]',
        'sub_A572F0 組語實測：4×sub_C6F260 + 6×sub_C6F2C0 = 16 + 24 = 40。'
        'v17[1]=v2 是賦值，不是第二次讀取'),
 1102: ('C2S[4] S2C[4]', '單一 u32 handle'),
 1036: ('C2S[28] S2C[]',
        'sub_A1AAD0 組語實測：1×sub_C6F800(4) + 6×sub_C6F880(24) = 28。'
        '每個玩家各送一包，含玩家座標 3 軸 + 球座標 3 軸'),
 6708: ('C2S[158] S2C[158]',
        '送出端 sub_A15760 → sub_A39B30，讀取端 sub_A3A220；'
        '41 個寫入/讀取完全對稱。長度 = 102 + 48×N（N=人數），'
        '真正的長度是 102 + 48×N（N=人數），由 schemas.ts 的 repeat 表達。'
        '抽取器把迴圈只算一次、且含條件尾段，所以固定報 158（= N=1 + 尾段）；'
        'check_sizes 的候選 102/150/158 正好對應 N=0 / N=1 / N=1+尾段。'
        '這裡登記 158 是為了鎖住抽取器目前的行為；真正的變長語意由 '
        'server/test/battle6708.ts 的 29 項測試涵蓋'),
 1042: ('C2S[10,16] S2C[8,16]',
        'sub_A1DD10 組語實測：4×u8 + 2×sub_C6F140(4) = 8（壓縮開）；'
        '4×u8 + 3×f32 = 16（壓縮關）。C2S 是 4×u8 + 3×座標 = 10 / 16'),
}
bad=0
for op,(want,why) in CASES.items():
    e=d.get(str(op))
    if not e: print(f'  ?? {op} 不在抽取結果'); bad+=1; continue
    c=sets(e,'c2s'); s=sets(e,'s2c')
    got=f'C2S{c} S2C{s}'.replace(' ','')
    ok = got==want.replace(' ','')
    print(('  OK ' if ok else '  ✗  ')+f'{op}: {got}'+('' if ok else f'  期望 {want}'))
    if not ok: print(f'      依據：{why}'); bad+=1
print('定點核對:', 'ALL OK' if bad==0 else f'{bad} 處不符')
sys.exit(1 if bad else 0)
