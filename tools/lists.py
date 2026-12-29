"""뱅크86 로드 목록 해석"""
from wid import *
import json,re
bl={int(k,16):v for k,v in json.load(open(ROOT+'/data/blocks.json')).items()}
code=rom[:0x20000]
starts={}
for m in re.finditer(rb'\xa2(..)\x22(..)\x80',code,re.S):
    v=int.from_bytes(m.group(1),'little');t=int.from_bytes(m.group(2),'little')
    if 0x8000<=v<0x8900: starts.setdefault(v,set()).add((hex(m.start()//0x8000<<16|0x8000|m.start()&0x7fff),hex(t)))
def parse(a):
    o=[];p=B+a+2
    while rom[p]!=0xff or rom[p+1]==0x7f:
        d=w16(p);q=w16(p+2);b=rom[p+4]
        off=(b&0x3f)*0x8000+(q&0x7fff)
        o.append((d,off,b,bl.get(off,{}).get('out')));p+=5
        if len(o)>20: break
    return o
if __name__=='__main__':
    for s in sorted(starts):
        print(hex(s),rom[B+s:B+s+2].hex(),sorted(starts[s])[:3],' | '.join(f'{d:04x}<{o:06x}{"*" if x is None else ""}' for d,o,b,x in parse(s)))
