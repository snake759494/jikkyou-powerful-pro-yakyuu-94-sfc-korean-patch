"""한글판 롬 빌더 기반: 4MB 확장, 압축, 포인터 교체, 위젯/맵/타일 편집"""
from lib import *
from PIL import ImageFont
import numpy as np, collections
from klz import dec
from asm65 import assemble
import wid
from wid import rom as ORIG
from blocks_fn import blk
from strip import tiles

def comp(d,flag):
    """코나미 LZ 압축"""
    n=len(d);o=bytearray();i=0;lit=bytearray();H=collections.defaultdict(list)
    def fl():
        k=0
        while k<len(lit):
            s=lit[k:k+31];o.append(0x80|len(s));o.extend(s);k+=31
        lit.clear()
    def add(j):
        if j+2<n: H[d[j:j+3]].append(j)
    while i<n:
        r=1
        while i+r<n and r<257 and d[i+r]==d[i]: r+=1
        bl=0;bp=0
        for j in reversed(H.get(d[i:i+3],())):
            if i-j>1000: break
            l=3
            while l<33 and i+l<n and d[j+l]==d[i+l]: l+=1
            if l>bl: bl=l;bp=j
            if l==33: break
        z=0
        while z<33 and i+2*z+1<n and d[i+2*z]==0: z+=1
        if d[i]==0 and r>=2 and r>=bl and r>=2*z-1:
            fl()
            if r<=32: o.append(0xe0|(r-2));L=r
            else: o+=bytes([255,r-2]);L=r
        elif r>=3 and r>=bl:
            r=min(r,33);fl();o+=bytes([0xc0|(r-2),d[i]]);L=r
        elif bl>=3 and bl>=z:
            fl();p=(0x3df+bp)&1023;o+=bytes([((bl-2)<<2)|p>>8,p&255]);L=bl
        elif z>=3:
            fl();o.append(0xa0|(z-2));o+=bytes(d[i+1:i+2*z:2]);L=2*z
        else: lit.append(d[i]);L=1
        for j in range(i,i+L): add(j)
        i+=L
    fl();t=len(o)+2;assert t<0x8000
    out=bytes([t&255,t>>8])+bytes(o)
    assert dec(out,0)[0]==bytes(d),'압축 검산 실패'
    return bytes([t&255,(t>>8)|(0x80 if flag else 0)])+bytes(o)

def untile(t,bpp):
    n=len(t);r=np.zeros((n,bpp*8),np.uint8)
    for p in range(bpp):
        r[:,(p//2)*16+(p&1):(p//2)*16+16:2]=np.packbits((t>>p)&1,axis=2)[:,:,0]
    return r.tobytes()

class Rom:
    def __init__(s):
        s.d=bytearray(ORIG)+bytearray(b'\xff'*0x200000);s.p=0x200000
        s.d[0x7fd7]=0x0c
        s.hook();s.stat={}
        s.wp=0x38000                      # 위젯용: 뱅크86 끝 빈 공간
        while s.d[s.wp-1]==0xff: s.wp-=1
        s.wp+=16
        s.post=[];s.W={};s.code=0x3f8000;s.syms={}         # 확장 코드 뱅크 FF
    def w16(s,a): return s.d[a]|s.d[a+1]<<8
    def alloc(s,b):
        if (s.p&0x7fff)+len(b)>0x8000: s.p=(s.p|0x7fff)+1
        a=s.p;s.d[a:a+len(b)]=b;s.p+=len(b);assert s.p<=0x3f8000;return a
    def hook(s):
        # A1F4: 뱅크값 bit7=0 이면 확장뱅크(C0~FF)
        h,_=assemble(""".a8
.x16
 sep #$20
 lda $860000,x
 bmi old
 and #$40
 sta $1f
 lda $860000,x
 ora #$C0
 sta $02
 rtl
old:
 and #$40
 sta $1f
 lda $860000,x
 and #$BF
 sta $02
 rtl
""",0xff8000)
        s.d[0x3f8000:0x3f8000+len(h)]=h;s.code_p=0x3f8000+len(h)
        assert s.d[0x21f4:0x2206]==bytes.fromhex('e220bf000086 2940 851f bf000086 29bf 8502'.replace(' ',''))
        s.d[0x21f4:0x2206]=bytes([0x22,0,0x80,0xff])+b'\xea'*14
    def asm(s,src):
        """확장 코드 뱅크에 추가, SNES 주소 반환"""
        a=0xff0000|0x8000|(s.code_p&0x7fff);b,S=assemble(src,a,s.syms)
        s.d[s.code_p:s.code_p+len(b)]=b;s.code_p+=len(b);return a,S
    def ptrs(s,off):
        """뱅크86 목록 안의 블록 포인터 위치"""
        r=[];a=(off&0x7fff)|0x8000;b=off>>15
        for i in range(0x30000,0x308b0):
            if ORIG[i]==a&255 and ORIG[i+1]==a>>8 and ORIG[i+2] in(b|0x80,b|0xc0): r.append(i)
        return r
    def ptr3(s,off,flag):
        v=(off&0x7fff)|0x8000;b=(off>>15)&0x3f
        assert off>=0x200000
        return bytes([v&255,v>>8,b|(0x40 if flag else 0)])
    def putblk(s,off,data,where=None):
        """원본 블록(off)을 새 데이터로 교체. where=특정 목록 주소 집합만"""
        fl=ORIG[off+1]&0x80
        a=s.alloc(comp(bytes(data),fl));ps=s.ptrs(off);assert ps,hex(off)
        for i in ps:
            if where and not any(w<=i-0x30000+0x8000<w2 for w,w2 in where): continue
            assert s.d[i:i+3]==ORIG[i:i+3],hex(i)
            s.d[i:i+3]=s.ptr3(a,ORIG[i+2]&0x40)
        return a
    def putwid(s,i,w,h,cells):
        """위젯 i 를 새 타일맵으로. cells[(x,y)]=워드, 크기표는 같은 모양을 찾아 사용"""
        p,sz,ow,oh,col,v=wid.widget(i)
        if (w,h)!=(ow,oh):
            for k in range(256):
                q=s.w16(wid.B+0x9a4d+k*2)
                if q==(w*2|h<<8): sz=k;col=0;break
            else: raise Exception(f'크기 없음 {w}x{h}')
        b=bytearray()
        for k in range(w*h):
            x,y=(k//h,k%h) if col else (k%w,k//w)
            b+=int(cells[x,y]).to_bytes(2,'little')
        s.W[i]=(bytes(b),sz)
    def laywid(s):
        """위젯 자료 배치: 남은 위젯이 쓰지 않는 원래 자리 + 뱅크 끝"""
        use=np.zeros(0x8000,bool);old=np.zeros(0x8000,bool)
        for i in range(wid.N):
            p,sz,w,h,c,v=wid.widget(i);p&=0x7fff;(old if i in s.W else use)[p:p+w*h*2]=True
        fr=old&~use;fr[s.wp-0x30000:]=True;done={};seg=[];i=0
        while i<0x8000:
            if fr[i]:
                j=i
                while j<0x8000 and fr[j]: j+=1
                seg.append([i,j]);i=j
            else: i+=1
        for i,(b,sz) in sorted(s.W.items(),key=lambda q:-len(q[1][0])):
            if b not in done:
                for g in seg:
                    if g[1]-g[0]>=len(b): done[b]=g[0];s.d[0x30000+g[0]:0x30000+g[0]+len(b)]=b;g[0]+=len(b);break
                else: raise Exception('위젯 공간 부족')
            v=done[b]|0x8000;a=wid.B+0x93ed+i*3;s.d[a:a+3]=bytes([v&255,v>>8,sz])
        print('위젯 남은 공간',sum(g[1]-g[0] for g in seg))
    def save(s,path):
        for f in s.post: f()
        s.laywid();d=s.d;d[0x7fdc:0x7fe0]=b'\xff\xff\0\0';c=sum(d)&0xffff
        d[0x7fdc:0x7fe0]=bytes([(c^0xffff)&255,(c^0xffff)>>8,c&255,c>>8]);open(path,'wb').write(d)

FD=ROOT+'/fonts/';BD=os.path.dirname(ROOT)+'/'
_fc={}
def font(name,sz):
    k=(name,sz)
    if k not in _fc: _fc[k]=ImageFont.truetype(name if ':' in name else FD+name,sz)
    return _fc[k]
SZ={'Galmuri7.ttf':8,'Galmuri9.ttf':10,'Galmuri11.ttf':12,'Galmuri11-Bold.ttf':12,'Galmuri11-Condensed.ttf':12,'Galmuri14.ttf':15}
def gl(c,fn='Galmuri11.ttf'):
    """픽셀 글꼴 글자 → (마스크, 기준선 기준 위 오프셋)"""
    k=(c,fn)
    if k in _fc: return _fc[k]
    f=font(fn,SZ[fn]);im=Image.new('L',(32,32));ImageDraw.Draw(im).text((8,24),c,font=f,fill=255,anchor='ls')
    g=np.array(im)>127;ys,xs=np.where(g)
    r=(np.zeros((0,3),bool),0) if len(ys)==0 else (g[ys.min():ys.max()+1,xs.min():xs.max()+1],24-ys.min())
    _fc[k]=r;return r
def outline(m,diag=True):
    p=np.pad(m,1);H,W=m.shape;o=np.zeros_like(m)
    for dy,dx in((0,1),(1,0),(0,-1),(-1,0))+(((1,1),(1,-1),(-1,1),(-1,-1)) if diag else ()): o|=p[1+dy:1+dy+H,1+dx:1+dx+W]
    return o&~m
def line(s,W,H,fn='Galmuri11.ttf',pitch=None,x0=0,base=None,sp=4,gap=1,align='c'):
    """한 줄 글자 마스크. pitch 지정 시 칸 가운데, 아니면 비례폭"""
    m=np.zeros((H,W),bool)
    if base is None: base=(H+10)//2+0
    if pitch:
        for i,c in enumerate(s):
            g,t=gl(c,fn)
            if not g.size: continue
            x=x0+i*pitch+(pitch-g.shape[1])//2;m[base-t:base-t+g.shape[0],x:x+g.shape[1]]|=g
        return m
    ws=[sp if c==' ' else gl(c,fn)[0].shape[1] for c in s];tot=sum(ws)+gap*(len(s)-1)
    assert tot<=W,(s,tot,W)
    x=x0 if align=='l' else (W-tot if align=='r' else (W-tot)//2)
    for c,w in zip(s,ws):
        g,t=gl(c,fn)
        if c!=' ': m[base-t:base-t+g.shape[0],x:x+w]|=g
        x+=w+gap
    return m
