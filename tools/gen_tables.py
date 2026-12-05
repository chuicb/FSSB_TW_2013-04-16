import json,collections
comp=json.load(open('tools/composer_seq.json'))
recv=json.load(open('tools/recv.json'))
def wseq(o):
    out=[];n=0
    for q in o['seq']:
        if q['k']=='W':
            n+=1; out.append((q['t'],q['a']))
    return out
byid=collections.defaultdict(list)
for o in comp:
    if o['op'].isdigit(): byid[int(o['op'])].append(o)
lines=[]
lines.append("| op | 方向 | 客戶端寫入序列 (C2S payload) | 伺服器→客戶端解讀 (S2C) |")
lines.append("|---:|---|---|---|")
for op in sorted(set(list(byid)+[int(k) for k in recv])):
    c=byid.get(op)
    r=recv.get(str(op))
    cw=''
    if c:
        seqs=[]
        for o in c[:2]:
            s=' , '.join(f"`{t}`" for t,a in wseq(o))
            if not s: s='(無欄位)'
            seqs.append(s)
        cw='<br>'.join(seqs)
    rw=''
    if r:
        ops=r.get('ops') or []
        t=[x['t'] for x in ops if x['t'] in ('u8','u16','u32','bytes','guid16')]
        if t: rw=' , '.join(f"`{x}`" for x in t)
        else: rw='(見 §)'
        rw+=f" <sub>{r.get('handler')} @{r.get('via')}</sub>"
    lines.append(f"| {op} | {'↔' if (c and r) else ('C2S' if c else 'S2C')} | {cw} | {rw} |")
open('tools/table_ops.md','w').write('\n'.join(lines))
print(len(lines))
print('\n'.join(lines[:8]))
