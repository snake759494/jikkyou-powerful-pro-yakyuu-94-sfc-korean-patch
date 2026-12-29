"""스프라이트 글자 (제자리 타일 교체)"""
from g4 import *
import json
J=json.load(open(BD+'/work/data/spr.json'))
def sq(b,cols,rows,at=0):
    """16x16 조각 목록 → 부품"""
    p=[]
    for j,r in enumerate(rows):
        for i,(c,y) in enumerate(r):
            for dy in range(2):
                for dx in range(2): p.append((i*16+dx*8,j*16+dy*8,b,(y+dy)*16+c+dx,0,0,at))
    return dict(w=cols*16,h=len(rows)*16,p=p)
J['클리어']=sq(0xbf28d,4,[[(4,6),(6,6),(8,6),(10,6)],[(12,6),(14,6),(0,8),(2,8)]])
J['재도전']=sq(0xbf28d,5,[[(4,8),(6,8),(8,8),(10,8),(12,8)],[(14,8),(0,10),(2,10),(4,10),(6,10)],[(8,10),(10,10),(12,10),(14,10),(0,12)]])
def run(b,x,y,w,h): return dict(w=w*8,h=h*8,p=[(i*8,j*8,b,(y+j)*16+x+i,0,0,0) for j in range(h) for i in range(w)])
for i in range(5): J[f'구종A{i}']=run(0x6d433,i*3,0,3,2);J[f'구종B{i}']=run(0x6d433,i*3,8,3,2)
for n,b,i0,w in(('작은슛',0xc9d81,0x13,3),('작은싱커',0xc9d81,0x16,3),('작은포크',0xc9d81,0x19,3),('작은슬라이더',0xc9d81,0x1c,4),('작은커브',0xc981a,0x1e,2)):
    J[n]=dict(w=w*8,h=8,p=[(i*8,0,b,i0+i,0,0,0) for i in range(w)])
class Spr:
    def __init__(s,r): s.r=r;s.B={};s.done={};s.prev=[]
    def bl(s,b):
        if b not in s.B: s.B[b]=[a.copy() for a in tiles(blk(ORIG,b),4)]
        return s.B[b]
    def rast(s,n):
        q=J[n];im=np.zeros((q['h'],q['w']),np.uint8)
        for px,py,b,i,hf,vf,at in q['p']:
            t=tiles(blk(ORIG,b),4)[i];t=t[:,::-1] if hf else t;t=t[::-1] if vf else t
            y0,x0=max(0,py),max(0,px);y1,x1=min(q['h'],py+8),min(q['w'],px+8);u=t[y0-py:y1-py,x0-px:x1-px];im[y0:y1,x0:x1]=np.where(u>0,u,im[y0:y1,x0:x1])
        return im
    def put(s,n,fn):
        o=s.rast(n);im=fn(o.copy());s.prev.append((n,np.hstack([o,im])));q=J[n]
        q=dict(q,p=[p for k,p in enumerate(q['p']) if tuple(p[:6]) not in {tuple(z[:6]) for z in q['p'][k+1:]}]);own=np.full(o.shape,-1);P=[]
        for k,(px,py,b,i,hf,vf,at) in enumerate(q['p']):
            t=tiles(blk(ORIG,b),4)[i];t=t[:,::-1] if hf else t;t=t[::-1] if vf else t
            y0,x0=max(0,py),max(0,px);y1,x1=min(q['h'],py+8),min(q['w'],px+8);P.append((t.copy(),y0,x0,y1,x1));v=own[y0:y1,x0:x1];v[t[y0-py:y1-py,x0-px:x1-px]>0]=k
        for k,(px,py,b,i,hf,vf,at) in enumerate(q['p']):   # 새 그림에서 처음 칠해지는 자리는 맨 위 조각이 맡음
            t,y0,x0,y1,x1=P[k];v=own[y0:y1,x0:x1];v[(v<0)]=k
        for k,(px,py,b,i,hf,vf,at) in enumerate(q['p']):
            u,y0,x0,y1,x1=P[k];z=(own[y0:y1,x0:x1]==k)
            if not z.any(): continue
            w=u[y0-py:y1-py,x0-px:x1-px];w[z]=im[y0:y1,x0:x1][z];Z=np.zeros((8,8),bool);Z[y0-py:y1-py,x0-px:x1-px]=z
            if vf: u=u[::-1];Z=Z[::-1]
            if hf: u=u[:,::-1];Z=Z[:,::-1]
            t=s.bl(b)[i];dn=s.done.setdefault((b,i),np.zeros((8,8),bool))
            if (t[dn&Z]!=u[dn&Z]).any(): print('스프라이트 충돌',n,px,py,hex(b),i)
            t[Z]=u[Z];dn|=Z
    def write(s):
        for b,t in s.B.items(): s.r.putblk(b,untile(np.array(t),4))
def pill(o):
    m=o>0;e=m.copy();p=np.pad(m,3)
    for dy in range(-3,4):
        for dx in range(-3,4):
            if abs(dy)+abs(dx)<=3: e&=p[3+dy:3+dy+o.shape[0],3+dx:3+dx+o.shape[1]]
    return np.where(e|(m&(o<12)&(o>1)),14,o).astype(np.uint8)
def like2(o,m,fi,ol,sd=None):
    im=np.zeros_like(o);im[dil(m)]=ol;im[m]=fi;return im
def sprites(r):
    S=Spr(r)
    G=lambda s,w,h:text(s,w,h,'eHv',gap=1,maxr=1.12)
    H=32
    for n,a in(('선공','선'),('후공','후')):
        def f(o,a=a):
            im=pill(o);m=place(32,48,G(a,14,16),9,6)|place(32,48,G('공',15,16),24,6);return bevel(im,m)
        S.put(n,f)
    for n,a in(('있음','있음'),('없음','없음')):
        def f(o,a=a):
            im=pill(o);k=(slice(8,25),slice(12,41));im[k]=o[k]
            bevel(im,place(32,104,G('제',16,16),42,8),RED);return bevel(im,place(32,104,G(a,27,16),61,8))
        S.put(n,f)
    def bub(parts,y,h):
        def f(o):
            im=o.copy();im[np.isin(o,(3,4,6,7))]=1;H,W=o.shape;ok=im==1;m=np.zeros((H,W),bool)
            for s_,x,w in parts: m|=place(H,W,text(s_,w,h,'eHv',gap=2,maxr=1.12),x,y)
            g=dil(m);sd=np.zeros_like(g);sd[1:]=g[:-1]
            assert not (m&~ok).any();im[sd&~g&ok]=CS;im[g&~m&ok]=CO;im[m]=CF
            return im
        return f
    S.put('클리어',bub([('클리어',8,38),('!',50,4)],7,14));S.put('재도전',bub([('재도전',9,50),('!',65,5)],19,15))
    for i,s_ in enumerate(('슬라이더','커브','포크','싱커','슛')): S.put(f'구종A{i}',pit(s_))
    for i,s_ in enumerate(('팜볼','너클','스크루','SFF','속임수')):
        if s_!='SFF': S.put(f'구종B{i}',pit(s_))
    for n in J:
        if n[:2]=='작은':
            def f(o,n=n):
                m=line(n[2:],o.shape[1],8,G7,base=8,gap=0,sp=0);im=np.zeros_like(o);im[m]=5;im[1::2][m[1::2]]=4;return im
            S.put(n,f)
    return S
CF,CO,CS=6,4,3
def pit(s_):
    def f(o):
        for fn,gp in((G11,1),(G9,1),(G9,0),(G7,1),(G7,0),(G7,-1)):
            try: m=line(s_,24,16,fn,base=13 if fn==G11 else 12,gap=gp,sp=0);assert m[:,1:23].sum()==m.sum();break
            except AssertionError: pass
        g=dil(m);im=np.zeros_like(o);im[g]=PO;im[m]=PF;up=m.copy();up[6:]=0;im[up]=PT;lo=m.copy();lo[:10]=0;im[lo]=8;return im
    return f
PF,PT,PO=9,10,7
if __name__=='__main__':
    import sys
    if len(sys.argv)>1:
        for n in sys.argv[1:]:
            for r in Spr(None).rast(n): print(''.join('.' if c==0 else '%x'%c for c in r))
        sys.exit()
    from strip import PAL
    from core import Rom
    S=sprites(Rom());ims=[(n,Image.fromarray(PAL[im]).resize((im.shape[1]*3,im.shape[0]*3),0)) for n,im in S.prev]
    for n in J:
        if not any(n==q for q,_ in S.prev): im=S.rast(n);ims.append((n,Image.fromarray(PAL[im]).resize((im.shape[1]*4,im.shape[0]*4),0)))
    sheet(ims,OUT+'q1.png',3,1)
