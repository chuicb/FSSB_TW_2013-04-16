import json,collections
comp=json.load(open('tools/composer_seq.json'))
recv=json.load(open('tools/recv_da.json'))
SZ={'i8':1,'u8':1,'i16':2,'u16':2,'i32':4,'u32':4,'f32':4,'guid':16}
def layout(seq):
    off=0; out=[]
    for q in seq:
        if q['k']!='W': continue
        t=q['t']; a=q['a']
        if t=='bytes':
            out.append((off,'bytes',a)); off=None  # variable
        else:
            out.append((off,t,a)); off=(off+SZ[t]) if off is not None else None
    return out
byid=collections.defaultdict(list)
for o in comp:
    if o['op'].isdigit(): byid[int(o['op'])].append(o)
rows=[]
for op in sorted(set(list(byid))|{int(k) for k in recv}):
    cs=byid.get(op,[]); rc=recv.get(str(op))
    cand=cs[0] if cs else None
    lay=layout(cand['seq']) if cand else []
    fields=' '.join(f"[{o}]{t}"+("*" if t=="bytes" else "") for o,t,a in lay) if lay else ("(空)" if cand else "—")
    # mirror check
    mir='?'
    if cand and rc:
        cw=[q['t'] for q in cand['seq'] if q['k']=='W']
        rw=[q['t'] for q in rc['ops'] if q['t'] in ('u8','u16','u32','bytes','guid16')]
        if len(cw)==len(rw):
            mir='✔ 一致' if all(('i' in a or a=='u') and a[1:]==b[1:] for a,b in zip(cw,rw)) else '△ 數量一致'
        else: mir=f'✗ C2S {len(cw)} / S2C {len(rw)}'
    rows.append((op, len(cs), rc and rc['handler'], fields, mir))
with open('tools/opcode_table.md','w') as f:
    f.write("| opcode | C2S 發送點 | payload 佈局（偏移:型別） | S2C 處理函式 | 鏡像檢查 |\n")
    f.write("|---:|---:|---|---|---|\n")
    for op,n,h,fields,mir in rows:
        f.write(f"| **{op}** | {n} | {fields} | {h or '—'} | {mir} |\n")
print(open('tools/opcode_table.md').read()[:2000])
print("...rows",len(rows))
