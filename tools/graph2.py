"""2bpp 그림 글자: 판정, 수비위치, 팝업"""
from big import *
from text2 import txt
from text2b import orig as _o
def raster(i,base,b1=0x4183c):
    """base 블록이 타일 0x90 에 있을 때 위젯 원본"""
    T=list(tiles(blk(ORIG,b1),2));T+=[np.zeros((8,8),np.uint8)]*0x100;d=tiles(blk(ORIG,base),2);T[0x90:0x90+len(d)]=list(d)
    w,h,c=wid.cells(i);im=np.zeros((h*8,w*8),np.uint8)
    for (x,y),t in c.items():
        a=T[t&0x3ff]
        if t&0x4000:a=a[:,::-1]
        if t&0x8000:a=a[::-1]
        im[y*8:y*8+8,x*8:x*8+8]=a
    return im
class Pop:
    def __init__(s,r,blkoff,ids):
        s.r=r;s.o=blkoff;d=tiles(blk(ORIG,blkoff)+bytes(0x160 if blkoff==0xdf61b else 0),2);s.n=len(d);s.T=[t.copy() for t in d];s.ix={};s.blank=None
        ref={(t&0x3ff)-0x90 for i in ids for t in wid.cells(i)[2].values()}
        s.free=[k for k in range(s.n) if k in ref or not d[k].any()]
        s.keep=[k for k in range(s.n) if k not in s.free]
        b=[t for i in ids for t in wid.cells(i)[2].values() if (t&0x3ff)<0x90 or (t&0x3ff)>=0x90+s.n]
        s.b=collections.Counter(t&0x3ff for t in b).most_common(1)[0][0] if b else None
        for k in s.free: s.T[k]=np.zeros((8,8),np.uint8)
    def put(s,i,im):
        w,h,c=wid.cells(i);at=collections.Counter(t&0x3c00 for t in c.values()).most_common(1)[0][0];cs={}
        for y in range(h):
            for x in range(w):
                a=im[y*8:y*8+8,x*8:x*8+8]
                for f,b in((0,a),(0x4000,a[:,::-1]),(0x8000,a[::-1]),(0xc000,a[::-1,::-1])):
                    if b.tobytes() in s.ix: cs[x,y]=s.ix[b.tobytes()]|f|at;break
                else:
                    assert s.free,('팝업 타일 부족',hex(s.o));k=s.free.pop(0);s.T[k]=a.copy();s.ix[a.tobytes()]=k+0x90;cs[x,y]=(k+0x90)|at
        s.r.putwid(i,w,h,cs)
    def done(s):
        print('팝업',hex(s.o),'남은 타일',len(s.free),'보존',len(s.keep));s.r.putblk(s.o,untile(np.array(s.T),2))
def outl(m,fill,ol): return np.where(m,fill,np.where(dil(m),ol,0)).astype(np.uint8)
def like(o,s,fill=1,ol=2,f='eHv',maxr=1.12):
    """원본 채움 영역과 같은 자리·높이에 새 글자"""
    x0,y0,x1,y1=bbox(o==fill);H,W=o.shape
    y0=max(y0,1);y1=min(y1,H-1);x0=max(x0,1);x1=min(x1,W-1)
    return outl(place(H,W,text(s,x1-x0,y1-y0,f,maxr=maxr),x0,y0),fill,ol)
JUD=['볼','스트라이크','아웃','파울','체인지','데드볼','볼넷','페어','세이프','타임','투구 연습','게임 세트','인필드플라이']
FPOS=['투수','포수','1루수','2루수','3루수','유격수','좌익수','중견수','우익수','지명타자']
def judge(r,prev=None):
    b=0x28000-0x8000
    for i,s in enumerate(JUD):
        a=0x48000+(wid.w16(b+0x8bef+i*2)&0x7fff);T=tiles(ORIG[a:a+0x150],2);o=np.vstack([np.hstack(T[k*7:k*7+7]) for k in range(3)])
        x0,y0,x1,y1=bbox(o==1);y0=max(3,min(y0,4));y1=20;m=place(24,56,text(s,51,y1-y0,'dEb',maxr=1.15,gap=1),2,y0)
        d=dil(m);d2=d.copy();d2[1:,1:]|=d[:-1,:-1];im=np.where(m,1,np.where(d2,2,0)).astype(np.uint8)
        r.d[a:a+0x150]=untile(im.reshape(3,8,7,8).swapaxes(1,2).reshape(21,8,8),2)
        if prev is not None: prev.append((s,o,im))
    for i,s in enumerate(FPOS):
        p=wid.w16(b+0x8bbe+(i+1)*3);assert ORIG[b+0x8bc0+(i+1)*3]==0x90;a=0x80000+(p&0x7fff)
        im=txt(s,48,al='c');r.d[a:a+0xc0]=untile(im.reshape(2,8,6,8).swapaxes(1,2).reshape(12,8,8),2)
        if prev is not None: prev.append((s,im,im))
TM=['야쿠르트','거인','한신','히로시마','요코하마','주니치','세이부','긴테쓰','오릭스','다이에','닛폰햄','롯데','센트럴','퍼시픽']
def popups(r,prev=None):
    def go(blkoff,items):
        P=Pop(r,blkoff,[i for i,_ in items])
        for i,s in items:
            o=raster(i,blkoff)
            if callable(s): im=s(o)
            else: im=like(o,s)
            P.put(i,im)
            if prev is not None: prev.append((f'{i}',o,im))
        P.done()
    go(0x5473f,[(355,'홈런'),(352,'2점'),(353,'3점'),(354,'만루')])
    def ent(o):
        return np.vstack([like(o[:32],'인정'),like(o[32:],'2루타')])
    go(0x54a8d,[(367,ent)]);go(0xb8000,[(356,'게임 세트')]);go(0xb821e,[(413,'체인지')]);go(0x9e7d8,[(234,'무승부'),(235,'재경기')])
    def cap(o):
        im=np.zeros_like(o);im[:16]=txt('실황 담당',168,al='c');im[16:32,:72]=o[16:32,:72];im[16:32,72:]=txt('스포츠 아나운서',96,1)
        im[32:]=outl(place(24,168,text('아베 노리유키',130,20,'cBd'),19,2),1,2);return im
    go(0xdf61b,[(322,cap)])
    d=blk(ORIG,0x54d5b);n=bytearray()
    for t,s in enumerate(TM):
        T=tiles(d[t*0x120:t*0x120+0x120],2);o=np.vstack([np.hstack(T[k*6:k*6+6]) for k in range(3)])
        im=like(o,s,1,3,'dEb');n+=untile(im.reshape(3,8,6,8).swapaxes(1,2).reshape(18,8,8),2)
        if prev is not None: prev.append((s,o,im))
    r.putblk(0x54d5b,n)
if __name__=='__main__':
    P=np.array([(0,0,70),(255,255,255),(255,60,60),(255,220,0)],np.uint8)
    r=Rom();p=[];judge(r,p);popups(r,p)
    ims=[]
    for s,a,b in p: ims+=[(s,Image.fromarray(P[np.vstack([a,b])]))]
    sheet(ims,OUT+'q1.png',7,2)
