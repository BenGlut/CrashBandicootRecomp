#!/usr/bin/env python3
"""tr_findmod.py <track01.bin>: relocatable code modules in the level files of a Tomb Raider disc. Run from a project folder (uses tools/study)."""
import sys,struct,re,collections
sys.path.insert(0,'tools/study')
from psxfile import Disc
def entries(b,p,L,S):
    seen=set(); c=collections.Counter(); q=p; end=p+L
    while q<end:
        t=struct.unpack_from('<I',b,q)[0]; q+=4
        if t==0xffffffff and q==end: break
        o,k=t&~3,t&3
        if o+4>S or o in seen: return None
        seen.add(o); c[k]+=1
        if k==1: q+=4
    return c if q==end else None
def find(b):
    out=[]; o=0; n=len(b)
    while o+8<n:
        S=struct.unpack_from('<I',b,o)[0]
        if 0x400<=S<=0x40000 and S%4==0 and o+8+S<=n:
            L=struct.unpack_from('<I',b,o+4+S)[0]
            if 0x40<=L<=0x8000 and L%4==0 and o+8+S+L<=n:
                c=entries(b,o+8+S,L,S)
                if c and c[3]>4 and re.search(rb'\x08\x00\xe0\x03',b[o+4:o+4+S]): out.append((o,S,L,dict(c))); o+=8+S+L; continue
        o+=4
    return out
d=Disc(sys.argv[1]); mods=collections.defaultdict(list); tot=0
import hashlib
for p,l,s,k in d.files():
    if k=='form1' and (p.endswith(('.PSX','.MOD'))):
        r=find(d.read(l,s))
        for o,S,L,c in r:
            h=hashlib.sha1(d.read(l,s)[o+4:o+4+S]).hexdigest()[:8]; mods[h].append(p)
        if p in('DATA/FMV.MOD','DATA/JUNGLE.PSX','DATA/HOUSE.PSX','CUTS/CUT1.PSX','DATA/TITLE.PSX','DATA/TEMPLE.PSX'): print(p,[(hex(o),hex(S),hex(L),c) for o,S,L,c in r])
print('distinct modules',len(mods))
for h,v in sorted(mods.items(),key=lambda x:x[1][0]): print(h,len(v),v[0])
