"""위젯을 글꼴 조합별로 그리기: widsheet.py 시작 끝 이름"""
from lib import *
from wid import *
from strip import tiles
from blocks_fn import blk
import numpy as np
def vr(parts,n=0x8000):
    v=bytearray(n)
    for a,o in parts: d=blk(rom,o); v[a*2:a*2+len(d)]=d
    return bytes(v)
C2={'일반+팀':[(0,0x55707),(0x800,0x55f7d)],'구장':[(0,0x55707),(0x800,0x565c0)],'포지션':[(0,0x55707),(0x800,0x56f1e)],'히라':[(0,0x55707),(0x800,0x571ee)],'경기':[(0,0x4183c)],'스탭':[(0,0x9eb22),(0x800,0x9f6cb)]}
F2={k:tiles(vr(v,0x2000),2) for k,v in C2.items()}
C4={'메뉴4':[(0,0x67e00),(0x170,0x98000),(0x1000,0x9929f),(0x2000,0x9c81d),(0x3000,0x9a783)],'결과4':[(0,0x67e00),(0x170,0x98000),(0x1000,0x9929f),(0x2000,0xd0961),(0x3000,0xd0000)]}
F4={k:tiles(vr(v),4) for k,v in C4.items()}
def draw(i,F,pal):
    w,h,d=cells(i);im=np.zeros((h*8,w*8,3),np.uint8);im[:]=(0,0,70)
    for (x,y),t in d.items():
        k=t&0x3ff
        if k>=len(F): continue
        a=F[k]
        if t&0x4000: a=a[:,::-1]
        if t&0x8000: a=a[::-1]
        im[y*8:y*8+8,x*8:x*8+8]=pal[a]
    return Image.fromarray(im)
P2=np.array([(0,0,70),(130,130,130),(200,200,200),(255,255,255)],np.uint8)
from strip import PAL as P4
if __name__=='__main__':
    a,b,name=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    rows=[]
    for i in range(a,min(b,N)):
        w,h,d=cells(i);mx=max(t&0x3ff for t in d.values())
        ks=['일반+팀','경기','스탭'] if mx<0x100 else ['일반+팀','구장','포지션','히라','스탭']
        ims=[draw(i,F2[k],P2) for k in ks] if mx<0x200 else []
        if mx>=0x196: ims+=[draw(i,F4[k],P4) for k in F4]
        W=sum(m.width+6 for m in ims);H=max(m.height for m in ims)
        r=Image.new('RGB',(W+26,H+2),(60,0,60));ImageDraw.Draw(r).text((0,0),str(i),fill=(255,255,0));x=26
        for m in ims: r.paste(m,(x,0));x+=m.width+6
        rows.append(r)
    # 열 배치
    cols=[[]];y=0
    for r in rows:
        if y+r.height>1000: cols.append([]);y=0
        cols[-1].append(r);y+=r.height
    W=sum(max(r.width for r in c) for c in cols);im=Image.new('RGB',(W,1000));x=0
    for c in cols:
        y=0
        for r in c: im.paste(r,(x,y));y+=r.height
        x+=max(r.width for r in c)
    im.save(OUT+name+'.png');print(name,im.size)
