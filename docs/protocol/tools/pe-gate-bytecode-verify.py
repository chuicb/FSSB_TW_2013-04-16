#!/usr/bin/env python3
"""Verify the two P2P gate constants in the BINARY, not in the decompiler listing.

Why this exists
---------------
Every earlier gate check (AUDIT-inventory 14.6, 35) read the IDA decompilation
`FreeStyleU_DEVM.exe.c`. That was the one assumption still shared by the TX path,
the RX path and the volumes: all three come from the same listing, produced in one
session and read by my own regexes. Section 35.5 named this as the weakest link.

This tool ignores the listing. It parses the PE headers itself, maps the
constructor's virtual address to a file offset, disassembles those bytes with
objdump, and reads the gate stores out of the machine code:

    movl $0x0, 0x278(%ecx)    0x278 = 632 = 158*4  -> opt_idx_158   = 0
    movl $0x0, 0x17c(%ecx)    0x17c = 380 =  95*4  -> m_Udpsizepacking first 0
    movl $0x1, 0x17c(%edx)    then 1, at a HIGHER address       -> final value 1

Two things this caught that the listing-based checks could not:

 1. LAST-WRITE-WINS ORDER IS REAL. Slot 95 is written twice. The final value comes
    from `05 7c 01 00 00 01` at 0x00AE995B, which is a later instruction. Reading
    only the first store gives 0 and would invert every m_Udpsizepacking length.

 2. THE SECOND STORE USES A DIFFERENT BASE REGISTER. It is `0x17c(%edx)`, not
    `0x17c(%ecx)`. A regex pinned to `(%ecx)` finds one store and silently misses
    the one that decides the value. Scan the displacement, not the register.

PE layout note (a real trap that cost this pass some time):
  Section headers carry BOTH VirtualSize and SizeOfRawData, and they differ:
      .data  VirtualSize 0x88000   SizeOfRawData 0x28000
  `objdump -h` prints the Size column as VirtualSize. Reading that as the raw
  size makes the .data range end 0x60000 too early and puts addresses such as
  0x011B67F0 ("outside any section") -- a false alarm that looks like the
  singleton does not exist. Use SizeOfRawData for file mapping and VirtualSize
  for address-range containment.

Exit 0 = both gates confirmed from machine code with the recorded values.
"""
import re, struct, subprocess, sys, os

HERE=os.path.dirname(os.path.abspath(__file__))
EXE=os.path.join(HERE,'..','..','..','FreeStyleU_DEVM.exe')

CTOR=0x00AE8E10
# Slot -> (name, expected final value). Offsets are 4*slot.
SLOTS={158:('opt_idx_158',0), 95:('m_Udpsizepacking',1)}
SCAN=0x1800                      # bytes of the constructor to disassemble

def image_base(data):
    """ImageBase from the optional header. Section VAs are RVAs, not absolute."""
    pe=struct.unpack_from('<I',data,0x3c)[0]
    return struct.unpack_from('<I',data,pe+24+28)[0]

def sections(data):
    pe=struct.unpack_from('<I',data,0x3c)[0]
    nsec=struct.unpack_from('<H',data,pe+6)[0]
    optsz=struct.unpack_from('<H',data,pe+20)[0]
    out={}
    for i in range(nsec):
        o=pe+24+optsz+i*40
        name=data[o:o+8].rstrip(b'\0').decode('latin1')
        vsz,va,rawsz,rawoff=struct.unpack_from('<IIII',data,o+8)
        out[name]=(vsz,va,rawsz,rawoff)
    return out

def va_to_off(secs,va,base):
    """Absolute VA -> file offset.

    Traps encoded here, both of which produced wrong answers before:
      * Section headers store RVAs, not absolute VAs. `0x00AE8E10` is an
        absolute VA (IDA's form); its RVA is `0x00AE8E10 - ImageBase`.
        Mapping the absolute VA as if it were an RVA lands 0x400000 bytes too
        far along and yields `4d fc 33` instead of the `55 8b ec` prologue.
      * `objdump -h` prints VirtualSize in its Size column; use SizeOfRawData
        for file mapping and VirtualSize only for address containment.
    """
    rva=va-base
    for name,(vsz,sva,rawsz,rawoff) in secs.items():
        if sva<=rva<sva+rawsz:
            return rawoff+(rva-sva)
    return None

def main():
    if not os.path.exists(EXE):
        print('missing binary:',EXE); return 2
    data=open(EXE,'rb').read()
    base=image_base(data)
    secs=sections(data)
    print('ImageBase 0x%08X (section VAs below are RVAs)' % base)
    print('sections (VirtualSize / SizeOfRawData -- they differ, do not conflate):')
    for n,(vsz,sva,rawsz,rawoff) in secs.items():
        print('  %-9s VSz=%-9s RawSz=%-9s VA=0x%08X off=0x%08X'
              % (n,hex(vsz),hex(rawsz),sva,rawoff))

    off=va_to_off(secs,CTOR,base)
    if off is None:
        print('*** constructor VA not inside any raw section ***'); return 1
    # Map back to the ADDRESS objdump will label, and verify the prologue there.
    # .text happens to have VA == RawOffset (both 0x1000), so passing the bare
    # file offset to objdump works by accident here and would break for any
    # section where they differ. Always slice the prologue out of `data` by file
    # offset, and tell objdump the real virtual address.
    vsz,sva,rawsz,rawoff=secs['.text']
    if not (sva<=CTOR-base<sva+rawsz):
        print('*** constructor is not in .text as expected ***'); return 1
    print('\nconstructor 0x%08X -> file offset 0x%08X (.text VA=0x%08X off=0x%08X)'
          % (CTOR,off,sva,rawoff))

    prolog=data[off:off+3]
    ok=prolog[:3]==b'\x55\x8b\xec'
    print('  first bytes at that file offset: %s  %s'
          % (prolog.hex(),'push ebp; mov ebp,esp -- function prologue'
             if ok else '*** not a function prologue -- wrong mapping ***'))
    if not ok:
        return 1

    txt=secs['.text']
    p=subprocess.run(['objdump','-D','-b','binary','-m','i386',
                      '--adjust-vma=0x00400000',
                      '--start-address=%d'%CTOR,
                      '--stop-address=%d'%(CTOR+SCAN), EXE],
                     capture_output=True,text=True)
    if p.returncode!=0:
        print('*** objdump failed:',p.stderr[:200]); return 1
    lines=p.stdout.split('\n')

    # Collect every immediate store whose DISPLACEMENT is a gate slot.
    # Deliberately not keyed on the base register: the second slot-95 store
    # uses %edx while the first uses %ecx.
    stores={s:[] for s in SLOTS}
    pat=re.compile(r'^\s*([0-9a-f]+):.*\bmovl\s+\$0x([0-9a-f]+),0x([0-9a-f]+)\(%[a-z0-9]+\)')
    for l in lines:
        m=pat.match(l)
        if not m: continue
        addr=int(m.group(1),16); val=int(m.group(2),16); disp=int(m.group(3),16)
        for slot in SLOTS:
            if disp==4*slot:
                stores[slot].append((addr,val,m.group(0).strip()))

    problems=[]
    for slot,(name,expect) in SLOTS.items():
        print('\n%s  (slot %d, displacement 0x%x, expected %d)'
              % (name,slot,4*slot,expect))
        hits=sorted(stores[slot])
        if not hits:
            print('  *** no immediate store found to 0x%x ***' % (4*slot))
            problems.append(name); continue
        for addr,val,ins in hits:
            print('  0x%08X  = %-3d  %s' % (addr,val,ins[:60]))
        final=hits[-1][1]                    # highest address = last executed
        print('  final store (highest address): %d' % final)
        if len(hits)>1:
            print('  NOTE: %d stores -- last-write-wins decides the value' % len(hits))
        if final!=expect:
            print('  *** expected %d, machine code says %d ***' % (expect,final))
            problems.append(name)
        else:
            print('  OK -- matches the recorded value')

    if problems:
        print('\n*** %d gate(s) disagree with the listing: %s' % (len(problems),problems))
        return 1
    print('\nBoth gates confirmed from MACHINE CODE, independent of the decompiler listing.')
    print('  opt_idx_158       0x278(%ecx) = 0        -> `else` arm  (float32)')
    print('  m_Udpsizepacking  0x17c = 0 then 1       -> `if` arm    (float16)')
    return 0

if __name__=='__main__':
    sys.exit(main())
