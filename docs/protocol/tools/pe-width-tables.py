#!/usr/bin/env python3
"""Read the composer WRITER and READER width tables out of machine code.

Why this exists
---------------
Sections 63-67 verified the gates: their values, that they are never rewritten,
and that `!= 0` is the only comparison form -- all from the binary. What was still
taken from my own parser on the IDA listing was the WIDTH of each writer/reader
call, which is the input to every payload-length figure. This tool reads those
widths straight out of the instructions.

Two different mechanisms, which is why one extraction rule cannot serve both:

  WRITERS  (sub_C6F580..sub_C6F8C0, cursor at this+0x4004)
    write the value, then bump the cursor:   add $0xN, %reg ; mov %ax,0x4004(..)
    The width is the `add` immediate BEFORE the function's `ret`.

  READERS  (sub_C6F0E0..sub_C6F320, cursor at this+0x4004 as well -- NOT 0x1001)
    compute the source pointer and call a memcpy-shaped helper (0xFE0CC4) with the
    LENGTH AS THE THIRD PUSHED ARGUMENT, so the width is the `push $0xN`
    immediately before that call. They do not increment the cursor with `add`;
    they compute `lea 0x4(%edx,%ecx,1)` and move the cursor by a full store.

Traps that produced wrong tables before:
  * Taking the first `add $imm` in a reader window yields 0xc (12) -- that is
    `add $0xc,%esp`, the STACK CLEANUP after the call, not a cursor advance. A
    constant can be stack bookkeeping.
  * Assuming the reader cursor is at 0x1001: it is the same 0x4004 as the writer.
  * Disassembling a window and taking the last `add` catches the NEXT function,
    because these functions are packed back to back. Stop at `ret`.
  * The listing addresses are absolute VAs; the file offset is `va - 0x400000`.
    Using the VA as a file offset reads unrelated bytes (this cost a repeat of the
    same mistake three times in this audit).
  * objdump labels this region `.data` because the file offset lands there, but
    the ADDRESSES are in .text. Trust the addresses, not the section label.

Exit 0 = both tables match the values the rest of the audit depends on.
"""
import subprocess, re, sys, os

HERE=os.path.dirname(os.path.abspath(__file__))
EXE=os.path.join(HERE,'..','..','..','FreeStyleU_DEVM.exe')
BASE=0x00400000
MEMCPY=0xfe0cc4

WRITERS={0xC6F580:2, 0xC6F5C0:2, 0xC6F600:2, 0xC6F640:1, 0xC6F680:1,
         0xC6F6C0:4, 0xC6F700:4, 0xC6F740:4, 0xC6F780:4, 0xC6F7C0:4,
         0xC6F800:4, 0xC6F840:4, 0xC6F880:4, 0xC6F8C0:1}
READERS={0xC6F0E0:1, 0xC6F140:2, 0xC6F1A0:4, 0xC6F200:4,
         0xC6F260:4, 0xC6F2C0:4, 0xC6F320:1}

def disasm(va,span=0x80):
    return subprocess.run(['objdump','-D','-b','binary','-m','i386',
                           '--adjust-vma=%d'%BASE,
                           '--start-address=%d'%va,'--stop-address=%d'%(va+span),
                           EXE], capture_output=True,text=True).stdout

def writer_width(va):
    for l in disasm(va).split('\n'):
        if re.search(r'\bret\b',l): break          # do not read the next function
        m=re.search(r'\badd\s+\$0x([0-9a-f]+),%[a-z0-9]+',l)
        if m: return int(m.group(1),16)
    return None

def reader_width(va):
    last=None
    for l in disasm(va).split('\n'):
        if re.search(r'\bret\b',l): break
        m=re.search(r'\bpush\s+\$0x([0-9a-f]+)',l)
        if m: last=int(m.group(1),16)
        if re.search(r'\bcall\s+0x%x'%MEMCPY,l): return last
    return None

def main():
    if not os.path.exists(EXE):
        print('missing binary:',EXE); return 2
    bad=[]
    print('WRITER widths (cursor this+0x4004, `add $N` before `ret`)')
    for va,exp in sorted(WRITERS.items()):
        got=writer_width(va)
        ok=(got==exp)
        print('  0x%08X  %-4s expected %-2d  %s'
              % (va,'',exp,'OK' if ok else '*** got %s ***'%got))
        if not ok: bad.append(('writer',va,exp,got))

    print('\nREADER widths (`push $N` before the memcpy call at 0x%06X)' % MEMCPY)
    for va,exp in sorted(READERS.items()):
        got=reader_width(va)
        ok=(got==exp)
        print('  0x%08X  %-4s expected %-2d  %s'
              % (va,'',exp,'OK' if ok else '*** got %s ***'%got))
        if not ok: bad.append(('reader',va,exp,got))

    print('\nwriter widths: %s' % [WRITERS[k] for k in sorted(WRITERS)])
    print('reader widths: %s' % [READERS[k] for k in sorted(READERS)])
    print('float16 wire width from readers: sub_C6F140 pushes 0x2 -> 2 bytes')

    if bad:
        print('\n*** %d mismatches between machine code and the recorded tables' % len(bad))
        for b in bad: print('   ',b)
        return 1
    print('\nBoth width tables confirmed from machine code.')
    return 0

if __name__=='__main__':
    sys.exit(main())
