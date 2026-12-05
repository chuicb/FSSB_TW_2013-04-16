import re,subprocess,json
out=subprocess.run(["objdump","-d","--start-address=0xC73070","--stop-address=0xC73420","-M","intel","FreeStyleU_DEVM.exe"],capture_output=True,text=True).stdout
lines=out.split("\n")
# rebuild full instruction text: objdump wraps, join continuation lines
ins=[]
for l in lines:
    m=re.match(r"\s*([0-9a-f]+):\s+((?:[0-9a-f]{2} )+)\s*(.*)", l)
    if not m: continue
    ins.append([int(m.group(1),16), m.group(2).strip(), m.group(3).strip()])
# join where mnemonic empty (continuation bytes)
merged=[]
for a,b,t in ins:
    if t=="":
        if merged:
            merged[-1][1]+=" "+b
            continue
    merged.append([a,b,t])
res={}
for a,b,t in merged:
    mm=re.match(r"mov (DWORD|WORD|BYTE) PTR \[(e[abcd]x)\+0x([0-9a-f]+)\],0x([0-9a-f]+)$", t)
    if mm:
        res[int(mm.group(3),16)]=(mm.group(1), int(mm.group(4),16))
json.dump({str(k):v for k,v in sorted(res.items())}, open("tools/coder_consts.json","w"), indent=1)
for k,v in sorted(res.items()): print(hex(k), v[0], hex(v[1]) if v[1]>0xff else v[1])
