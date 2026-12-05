import re, json, os, bisect
CACHE='tools/fn_index.json'
def build():
    lines=open("FreeStyleU_DEVM.exe.c", errors='ignore').read().splitlines()
    idx=[]
    for i,l in enumerate(lines):
        if l.startswith('//----- ('):
            a=l[9:17]
            idx.append((i,a))
    json.dump(idx,open(CACHE,'w'))
    return lines,idx
def load():
    if os.path.exists(CACHE):
        lines=open("FreeStyleU_DEVM.exe.c", errors='ignore').read().splitlines()
        return lines,json.load(open(CACHE))
    return build()
def bounds(idx,addr):
    starts=[x[0] for x in idx]
    import bisect
    j=bisect.bisect_left(starts, idx[0][0])
    # binary search by scanning addresses (sorted by line)
    for k,(i,a) in enumerate(idx):
        if a==addr:
            return i, (idx[k+1][0] if k+1<len(idx) else None)
    return None,None
