"""4bpp 그림 글자 재배치 엔진"""
from big import *
from text2 import G11,GC,G9,G7
import maps
from maps import BASE,ENV
Z=[(0x2000,0x6ec45),(0x3000,0xd0000)]
O=[(0x2000,0x9c81d),(0x2800,0x9dfa4),(0x3000,0x9d1ad)]
ORD={0xaf50e:0x80d4,0xd771a:0x80e1,0x47bfe:0x80ee}   # 추가 글자판 N1을 3000에 싣는 화면
WE={}   # 위젯 환경
def we(ids,e):
    for i in ids: WE[i]=e
we(range(108,114),[]);we([114,122,123,218],O);we([125,132,133,134,135,240,242,244,245,254]+list(range(469,475))+[514,515,516],Z)
we([136],[(0x2000,0xd0961),(0x3000,0xd0000)]);we(range(126,132),[(0x2000,0xd15d5),(0x3000,0xd0000)]);we(range(414,442),[(0x2000,0xd1b8b),(0x3000,0xd0000)])
we([227,228,229,230,231,442,443,444],[(0x2000,0xcc660)])
we([137,410,411,412,475],'S');we([232],[(0x2000,0x9c81d),(0x3000,0x9d1ad),(0x2800,0xcaf3e)])   # 타임 투수교체의 능력표 머리
KEEPW=[213,215,216,217,219,220,221,222,223,224,225,226,233,214]   # 공통 틀 위젯(보존 참조)
class Eng:
    EXT={0xd15d5:0x2000,0xd0961:0x2000,0xcc660:0x1000,0xcb9c0:0x2000,0x9b9ac:0x2000,0xda9c5:0,0xdb46e:0x1000,0xdb25f:0x1000,0xc8000:0x1a00,0xdc3be:0x2800}
    LIVE={0xdc3be:0xd90,0xdb46e:0x1660,0xdb25f:0x1660}   # 엔딩 화면에서 1E00~1EFF 는 움직이는 그림 자리
    def __init__(s,r):
        s.r=r;s.B={};s.M={};s.W={};s.req=[];s.ref=collections.defaultdict(set);s.extra={}
    def bl(s,o):
        if isinstance(o,str):
            if o not in s.B: s.B[o]=[np.zeros((8,8),np.uint8)]*128;s.extra[o]=range(128)
            return s.B[o]
        if o not in s.B:
            d=blk(ORIG,o);t=[a.copy() for a in tiles(d,4)];n=len(t);s.B[o]=t+[np.zeros((8,8),np.uint8)]*max(0,s.EXT.get(o,0)//32-n);s.extra[o]=[i for i in range(n,len(s.B[o])) if not 0x1e00<=s.LIVE.get(o,-0x9999)+i*16<0x1f00]
        return s.B[o]
    def env(s,k):
        if k[0]=='m':
            x=maps.M[k[1]];return ENV[x] if isinstance(x,str) else BASE+x+([(0x3000,'N1')] if k[1] in ORD else [])
        x=WE[k[1]];return ENV[x] if isinstance(x,str) else BASE+x
    def res(s,e,t):
        """타일 번호 → (블록, 색인). 나중 항목 우선"""
        a=(t&0x3ff)*16
        for v,o in reversed(e):
            n=len(s.bl(o))
            if v<=a<v+n*16: return o,(a-v)//16
        return None
    def grid(s,k):
        if k[0]=='m':
            if k[1] not in s.M: s.M[k[1]]=[list(g) for g in maps.grid(k[1])]
            return s.M[k[1]]
        if k[1] not in s.W:
            w,h,c=wid.cells(k[1]);s.W[k[1]]=[[c[x,y] for x in range(w)] for y in range(h)]
        return s.W[k[1]]
    def rast(s,k,x,y,w,h):
        e=s.env(k);g=s.grid(k);im=np.zeros((h*8,w*8),np.uint8)
        for j in range(h):
            for i in range(w):
                t=g[y+j][x+i];q=s.res(e,t)
                if q is None: continue
                a=s.bl(q[0])[q[1]]
                if t&0x4000:a=a[:,::-1]
                if t&0x8000:a=a[::-1]
                im[j*8:j*8+8,i*8:i*8+8]=a
        return im
    def add(s,surf,w,h,fn,name=''):
        """surf=[(종류,번호,x,y)...] 첫 항목을 원본으로 그림"""
        k=surf[0];o=s.rast(k[:2],k[2],k[3],w,h);im=fn(o.copy());assert im.shape==o.shape,(name,im.shape,o.shape)
        s.req.append((surf,w,h,im,name,o))
    def inplace(s,k,cells,fn):
        """공유 타일을 제자리 수정: cells[행][열]=(x,y)"""
        e=s.env(k);g=s.grid(k);H,W=len(cells),len(cells[0]);im=np.zeros((H*8,W*8),np.uint8);ts=[]
        for j,row in enumerate(cells):
            for i,(x,y) in enumerate(row):
                t=g[y][x];q=s.res(e,t);a=s.bl(q[0])[q[1]]
                if t&0x4000:a=a[:,::-1]
                if t&0x8000:a=a[::-1]
                im[j*8:j*8+8,i*8:i*8+8]=a;ts.append((j,i,t,q))
        o=im.copy();n=fn(im);done={}
        for j,i,t,q in ts:
            a=n[j*8:j*8+8,i*8:i*8+8]
            if t&0x4000:a=a[:,::-1]
            if t&0x8000:a=a[::-1]
            if q in done and (done[q]!=a).any(): print('제자리 충돌',hex(q[0]),q[1])
            done[q]=a.copy()
        for q,a in done.items(): s.bl(q[0])[q[1]]=a
        return o,n
    def solve(s):
        rc=set()
        for surf,w,h,im,nm,o in s.req:
            for k in surf:
                g=s.grid(k[:2])
                for j in range(h):
                    for i in range(w): rc.add((k[0],k[1],k[2]+i,k[3]+j))
        surfs=[('m',m) for m in maps.M if maps.M[m]!='T' and m!=0xafd7b]+[('w',i) for i in WE]
        for i in KEEPW: WE[i]=[];surfs.append(('w',i))
        used=set();cand=set()
        for k in surfs:
            e=s.env(k);g=s.grid(k)
            for y,row in enumerate(g):
                for x,t in enumerate(row):
                    q=s.res(e,t)
                    if q: (cand if (k[0],k[1],x,y) in rc else used).add(q)
        free=collections.defaultdict(list)
        for q in sorted(cand-used): free[q[0]].append(q[1])
        for o,x in s.extra.items(): free[o]+=[i for i in x]
        s.free=free;kept=collections.defaultdict(dict)
        def reg(o,i):
            a=s.B[o][i]
            for f,b in((0,a),(0x4000,a[:,::-1]),(0x8000,a[::-1]),(0xc000,a[::-1,::-1])): kept[o].setdefault(b.tobytes(),(i,f))
        for o in s.B:
            fs=set(free[o])
            for i in range(len(s.B[o])):
                if i not in fs: reg(o,i)
        lack=collections.Counter();ch=set();base={b for _,b in BASE}
        # 공통 블록만 쓰는 요청 먼저
        def envs(surf):
            es=[s.env(k[:2]) for k in surf];c=[p for p in es[0] if all(p in e for e in es)]
            return c
        for surf,w,h,im,nm,o0 in sorted(s.req,key=lambda q:len(envs(q[0]))):
            c=envs(surf);spec=[p for p in c if p[1] not in base]+[p for p in reversed(c) if p[1] in base]
            at=[]
            for k in surf:
                g=s.grid(k[:2]);cc=collections.Counter()
                for j in range(h):
                    for i in range(w):
                        if g[k[3]+j][k[2]+i]&0x3ff: cc[g[k[3]+j][k[2]+i]&0x3c00]+=1+20*int(((o0[j*8:j*8+8,i*8:i*8+8]>1)&(o0[j*8:j*8+8,i*8:i*8+8]<12)).sum())
                at.append(cc.most_common(1)[0][0] if cc else 0x3800)
            for j in range(h):
                for i in range(w):
                    a=im[j*8:j*8+8,i*8:i*8+8];b=a.tobytes();r=None
                    for v,o in spec:
                        if b in kept[o]: q,f=kept[o][b];r=(v//16+q)|f;break
                    if r is None:
                        for v,o in spec:
                            if free[o]: q=free[o].pop(0);s.B[o][q]=a.copy();reg(o,q);r=v//16+q;break
                        else: lack[nm]+=1;r=0
                    for k,p in zip(surf,at):
                        s.grid(k[:2])[k[3]+j][k[2]+i]=r|p;ch.add(k[:2])
        s.lack=lack;s.ch=ch
        print('부족',dict(lack));print('남음',{(o if isinstance(o,str) else hex(o)):len(f) for o,f in free.items() if f})
    def write(s):
        assert not s.lack
        for o,t in s.B.items():
            if isinstance(o,str):
                from text2 import newlist
                a=s.r.alloc(comp(untile(np.array(t),4),0))
                for l in ORD.values(): newlist(s.r,l,bytes([0,0x30])+s.r.ptr3(a,0))
                continue
            n=len(blk(ORIG,o))//32;d=untile(np.array(t),4)
            if o in s.EXT:
                m=max([i for i in range(len(t)) if t[i].any()]+[n-1])+1;d=d[:m*32]
            if d!=blk(ORIG,o): s.r.putblk(o,d)
        for k in s.M:
            d=b''.join(int(t).to_bytes(2,'little') for r in s.M[k] for t in r)
            if d!=blk(ORIG,k): s.r.putblk(k,d)
        for k,i in sorted(s.ch):
            if k=='w':
                g=s.W[i];h,w=len(g),len(g[0]);s.r.putwid(i,w,h,{(x,y):g[y][x] for y in range(h) for x in range(w)})
# ---- 그리기 양식
BLUE=dict(f=9,t1=11,t2=10,s=8,b1=7,b2=8);RED=dict(f=4,t1=6,t2=5,s=3,b1=2,b2=3)
def sh(m,dx,dy):
    H,W=m.shape;o=np.zeros_like(m);o[dy:,dx:]=m[:H-dy,:W-dx];return o
def bevel(im,m,C=BLUE):
    """원본 로고식 입체 글자"""
    H,W=m.shape;s1=(sh(m,1,1)|sh(m,1,0)|sh(m,0,1))&~m;s2=(sh(m,2,2)|sh(m,1,2)|sh(m,2,1))&~m&~s1
    im[s2]=13;im[s1]=12
    p=np.pad(m,2);up=lambda k:p[2-k:2-k+H,2:2+W];dn=lambda k:p[2+k:2+k+H,2:2+W];lf=p[2:2+H,1:1+W];rt=p[2:2+H,3:3+W]
    def run(ax):
        r=np.zeros((H,W),int)
        for i in range(H if ax else W):
            v=m[i] if ax else m[:,i];j=0
            while j<len(v):
                if v[j]:
                    k=j
                    while k<len(v) and v[k]: k+=1
                    (r[i] if ax else r[:,i])[j:k]=k-j;j=k
                else: j+=1
        return r
    vr_,hr=run(0),run(1)
    im[m]=C['f'];im[m&(~rt|~lf)&(hr>=6)]=C['s'];im[m&dn(1)&~dn(2)&(vr_>=7)]=C['b2'];im[m&~dn(1)&(vr_>=4)]=C['b1']
    im[m&~up(2)&up(1)&(vr_>=7)]=C['t2'];im[m&~up(1)&(vr_>=3)]=C['t1'];im[m&~up(1)&~lf&(vr_>=7)]=1
    return im
def frame(o):
    """글자를 지운 틀"""
    H,W=o.shape;im=np.full_like(o,14);im[0]=15;im[0,0]=1;im[0,-1]=14;im[:,0]=np.where(im[:,0]==1,1,13);im[1:,-1]=13;im[-2]=13;im[-1]=12;return im
def logo(bl,rd=None,f='eHv',rx=74,hh=24):
    def g(o):
        H,W=o.shape;im=frame(o);y=3
        if rd:
            bevel(im,place(H,W,text(bl,rx-6,hh,f,gap=2,maxr=2.0 if bl=='VS' else 1.35),3,y));bevel(im,place(H,W,text(rd,W-rx-4,hh,f,gap=2),rx,y),RED)
        else: bevel(im,place(H,W,text(bl,W-8,hh,f,gap=2,maxr=1.2),3,y))
        return im
    return g
def bev(s,x,y,w,h,C=BLUE,bg=14,f='eHv',keep=False,maxr=1.15,gap=2):
    """틀 안쪽(배경 bg)에 입체 글자"""
    def g(o):
        H,W=o.shape;im=o.copy()
        if not keep: im[:]=bg
        return bevel(im,place(H,W,text(s,w,h,f,gap=gap,maxr=maxr),x,y),C)
    return g
def clean(o,cols):
    H,W=o.shape;t=np.isin(o,cols);im=o.copy()
    rm=[collections.Counter(o[y][~t[y]]).most_common(1)[0][0] if (~t[y]).any() else 14 for y in range(H)]
    cm=[]
    for x in range(W):
        v=o[2:H-3,x][~t[2:H-3,x]];c=collections.Counter(v).most_common(1);cm.append(13 if c and c[0][0]==13 and c[0][1]>=(H-5)*.6 else None)
    for y in range(H):
        for x in range(W):
            if t[y,x]: im[y,x]=13 if cm[x] and rm[y]==14 else rm[y]
    return im
def fitf(s,W):
    from text2 import width
    for fn,gap,sp in((G11,2,5),(G11,1,4),(G11,1,3),(GC,2,3),(GC,1,3),(GC,1,2),(G9,1,2),(G9,0,2),(G7,1,2),(G7,0,1)):
        if width(s,fn,gap,sp)<=W: return fn,gap,sp
    raise Exception(('폭 초과',s,W))
def lab(*segs,pairs=((9,8),(11,10)),base=None,cl=None):
    """작은 문구. segs=(x0,x1,글,정렬,쌍번호)"""
    def g(o):
        H,W=o.shape;cols=[c for p in pairs for c in p];ys=np.where(np.isin(o,[p[0] for p in pairs]))[0]
        im=clean(o,cols) if cl is None else cl(o)
        b=base if base is not None else (ys.min()+ys.max()+1+11+1)//2
        for q in segs:
            x0,x1,s=q[:3];al=q[3] if len(q)>3 else 'c';n=[(np.isin(o[:,x0:x1],[p[0]])).sum() for p in pairs];fi,ol=pairs[q[4] if len(q)>4 else int(np.argmax(n))]
            fn,gap,sp=fitf(s,x1-x0-2);bb=b-{G9:1,G7:2}.get(fn,0)
            m=np.zeros((H,W),bool);m[:,x0+1:x1-1]=line(s,x1-x0-2,H,fn,base=bb,sp=sp,gap=gap,align=al)
            im[outline(m,False)]=ol;im[m]=fi
        return im
    return g
def oval(s,w=48,h=21,f='dEb'):
    def g(o):
        im=np.where(np.isin(o,(13,14)),4,o).astype(np.uint8);m=place(40,56,text(s,w,h,f,maxr=1.15,gap=1),(56-w)//2,(40-h)//2)
        im[dil(m)&~m&(im==4)]=13;im[m]=14;return im
    return g
