# -*- coding: utf-8 -*-
"""Regenerate analysis/func_index.json and analysis/vtables.json from the
Hex-Rays C dump.  (These two files are git-ignored because they are multi-MB
derived data; everything else in analysis/ is small and committed.)"""
import re, json, sys

SRC = sys.argv[1] if len(sys.argv) > 1 else 'FreeStyleU_DEVM.exe.c'

def build_func_index():
    lines = open(SRC, encoding='utf-8', errors='replace').read().split('\n')
    out = {}
    cur = None
    for i, ln in enumerate(lines):
        m = re.match(r'^//----- \(([0-9A-F]{8})\) ', ln)
        if m:
            if cur: out[cur]['end'] = i
            cur = m.group(1)
            out[cur] = dict(addr='0x'+cur, start=i+1, end=i+1, sig='')
        elif cur and not out[cur]['sig'] and ln.strip() and not ln.startswith('//'):
            out[cur]['sig'] = ln.strip()[:300]
    if cur: out[cur]['end'] = len(lines)
    json.dump(out, open('analysis/func_index.json','w'))
    print('func_index.json:', len(out), 'functions')

def build_vtables():
    txt = open(SRC, encoding='utf-8', errors='replace').read()
    res = {}
    # collect "Class::`vftable'" declarations and the raw pointer lists IDA printed
    for m in re.finditer(r"// ([0-9A-F]+): using guessed type void \*([A-Za-z0-9_:]+?)::`vftable';", txt):
        va = int(m.group(1), 16); cls = m.group(2)
        res.setdefault(cls, [va, []])
    print('vftables found:', len(res))
    json.dump(res, open('analysis/vtables.json','w'))
build_func_index()
build_vtables()
