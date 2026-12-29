"""압축 블록 전수 수집: 뱅크86 목록의 포인터 + 맞닿은 블록 추적"""
from lib import *
import json
from klz import dec
rom=open(ROOT+'/data/orig.sfc','rb').read()
def l2p(b,a): return (b&0x3f)*0x8000+(a&0x7fff)
cand={}
for i in range(0x30000,0x38000-3):
    lo=rom[i]|rom[i+1]<<8;b=rom[i+2]
    if lo<0x8000 or not 0x80<=b<=0xff: continue
    bb=b&0xbf
    if not 0x84<=bb<=0x9f: continue
    cand.setdefault(l2p(bb,lo),[]).append((i,b))
def ok(o):
    n=(rom[o]|rom[o+1]<<8)&0x7fff
    if n<8: return None
    end=(o&~0x7fff)+0x8000
    if o+n>end: return None
    try: d,p=dec(rom[:o]+bytes([n&255,n>>8])+rom[o+2:o+n+2+64] if 0 else rom2(o,n),0)
    except IndexError: return None
    if p!=n or len(d)>0x10000: return None
    return d
def rom2(o,n): return bytes([n&255,n>>8])+rom[o+2:o+n]
res={}
for o,l in sorted(cand.items()):
    d=ok(o)
    if d is None: continue
    n=(rom[o]|rom[o+1]<<8)&0x7fff
    good=len(d)%16==0 or len(d)%2==0
    # 목록 문맥: 앞 2바이트가 VRAM 주소
    res[o]=dict(n=n,out=len(d),flag=rom[o+1]>>7,refs=[(hex(0x8000+i-0x30000),hex(b)) for i,b in l],good=good)
starts=set(res);chain=0
for o in res: res[o]['next']=(o+res[o]['n']) in starts
prev={o+res[o]['n'] for o in res}
for o in res: res[o]['prev']=o in prev
json.dump({hex(o):v for o,v in res.items()},open(ROOT+'/data/blocks.json','w'),indent=0)
g=[o for o in res if res[o]['next'] or res[o]['prev']]
print('후보',len(cand),'해제성공',len(res),'연결됨',len(g))
last=0
for o in g:
    v=res[o]; gap='' if o==last else f' <틈 {o-last}>'
    print(f"{o:06x} n={v['n']:04x} out={v['out']:05x} f{v['flag']} {v['refs'][0][0]}x{len(v['refs'])}{gap}"); last=o+v['n']
