"""엔딩 4종(제목·문구·벽지)"""
from g4t import *
from maps import P4
def bigtitle(items,y0,h,f='eHv',gap=3):
    """items=[(글,x,w)] 행별 색띠 + 왼쪽위 1, 오른쪽아래 d,e,f"""
    def g(o):
        H,W=o.shape;rc=[]
        for y in range(H):
            v=o[y][(o[y]>1)&(o[y]<13)];rc.append(collections.Counter(v).most_common(1)[0][0] if len(v) else 0)
        nz=[c for c in rc if c]
        ys=[i for i,c in enumerate(rc) if c]
        def col(y): return rc[min(max(y,ys[0]),ys[-1])] or col(y-1)
        im=np.zeros_like(o);m=np.zeros((H,W),bool)
        for s,x,w in items: m|=place(H,W,text(s,w,h,f,gap=gap,maxr=1.12),x,y0)
        s1=(sh(m,1,1)|sh(m,1,0)|sh(m,0,1))&~m;a=m|s1;s2=(sh(a,1,1)|sh(a,1,0)|sh(a,0,1))&~a;b=a|s2;s3=(sh(b,1,1)|sh(b,1,0)|sh(b,0,1))&~b
        im[s3]=15;im[s2]=14;im[s1]=13
        for y in range(H): im[y][m[y]]=col(y)
        p=np.pad(m,1);lf=p[1:-1,:-2];up=p[:-2,1:-1];im[m&(~lf|~up)]=1
        return im
    return g
def subt(s):
    def g(o):
        H,W=o.shape;cs=[c for c,_ in collections.Counter(o[o>0]).most_common(2)];p=np.pad(o,1);t=lambda c:sum(((p[1+dy:1+dy+H,1+dx:1+dx+W]==0)&(o==c)).sum() for dy,dx in((0,1),(1,0),(0,-1),(-1,0)))/(o==c).sum()
        ol,fi=sorted(cs,key=t,reverse=True);ys=np.where(o==fi)[0];b=(ys.min()+ys.max()+1+12)//2
        m=np.zeros((H,W),bool)
        for gap,sp in((3,8),(2,7),(1,6),(1,4)):
            if width(s,G11,gap,sp)<=W-4: break
        m[:,2:W-2]=line(s,W-4,H,G11,base=b,gap=gap,sp=sp);im=np.zeros_like(o);im[outline(m,True)]=ol;im[m]=fi;return im
    return g
from text2 import width
def wall(E,mp,x0,y0,s,fn,gap,base,sp=3,w=48,tx=(0,48)):
    """벽지: 글자 칸(x0,y0 48x48)을 새 글자로 바꾸고, 같은 무늬가 보이는 모든 곳에 합성"""
    o=maps.render(mp);cells=[(cx,cy) for cy in range(y0%48-48,256,48) for cx in range(x0%48-48,256,48) if ((cx-x0)//48+(cy-y0)//48)%2==0]
    mk=np.zeros((256,256),bool)
    for X0,Y0,X1,Y1 in RC[mp]: mk[Y0:Y1,X0:X1]=1
    V=np.zeros((48,48,16),int)
    for cx,cy in cells:
        ya,xa=max(0,cy),max(0,cx);yb,xb=min(256,cy+48),min(256,cx+48);q=o[ya:yb,xa:xb]
        for c in range(1,9): V[ya-cy:yb-cy,xa-cx:xb-cx,c]+=(q==c)&~mk[ya:yb,xa:xb]
    k=V.argmax(2).astype(np.uint8);n=k.copy();a=slice(tx[0],tx[1]);z=np.zeros((48,48),bool);z[6:42,1:47]=1
    reg=np.isin(k,(5,6,7))&z;ys,xs=np.where(reg);r=(slice(ys.min(),ys.max()+1),slice(xs.min(),xs.max()+1));n[r]=8
    m=line(s,48,48,fn,base=base,gap=gap,sp=sp);d=dil(m);sd=sh(d,1,1)&~d;n[sd]=7;n[d]=6;n[m]=5
    new=o.copy();cnt=0
    for cy in (0,):
        for cx,cy in cells:
            ya,xa=max(0,cy),max(0,cx);yb,xb=min(256,cy+48),min(256,cx+48);q=o[ya:yb,xa:xb];K=k[ya-cy:yb-cy,xa-cx:xb-cx];N=n[ya-cy:yb-cy,xa-cx:xb-cx]
            c=(q==K)&(K!=N)&np.isin(K,(5,6,7));e=(q==K)&(K!=N)&~mk[ya:yb,xa:xb]
            t=np.isin(K,(6,7))
            new[ya:yb,xa:xb]=np.where(e,N,q);cnt+=1
    g=E.grid(('m',mp));R=0
    for y in range(32):
        for x in range(32):
            a_=o[y*8:y*8+8,x*8:x*8+8];b_=new[y*8:y*8+8,x*8:x*8+8]
            if (a_!=b_).any(): E.add([m_(mp,x,y)],1,1,lambda _,b_=b_:b_.copy(),'벽지'+s);R+=1
    KK.append(np.hstack([k,n]));print('벽지',s,'칸',cnt,'타일',R)
    return new
KK=[]
RC={0xd6697:[(48,8,210,59),(16,64,243,83),(46,86,212,220)],0xd6b09:[(48,9,211,58),(40,64,219,83),(62,86,197,206)],0xd6fc4:[(56,32,203,83),(8,88,250,107),(70,110,188,196)],0xd741b:[(16,16,243,50),(16,72,243,91),(62,110,197,213)]}

m_=lambda a,x,y:('m',a,x,y)
def endings(E):
    A=E.add
    for mp in(0xd6478,0xd6922): A([m_(mp,7,1)],20,7,bigtitle([('우',4,44),('승',68,44),('!',122,14)],2,44),'우승!')
    A([m_(0xd6478,1,8)],30,3,subt('일본시리즈 우승 축하합니다!'),'일시');A([m_(0xd6922,2,8)],28,3,subt('리그 우승 축하합니다!'),'리그')
    A([m_(0xd6d75,7,3)],17,8,bigtitle([('아쉽다',7,122)],8,42,gap=8),'아쉽다');A([m_(0xd6d75,1,11)],30,3,subt('더 연습해서 일본 제일이 되자!'),'연습')
    A([m_(0xd723c,2,2)],28,5,bigtitle([('시나리오',10,100),('모드',118,48),('클리어',174,42)],3,26,gap=2) if 0 else bigtitle([('시나리오',9,92),('모드',109,44),('클리어',161,68-10)],3,26,gap=2),'시클')
    A([m_(0xd723c,1,9)],30,3,subt('전 시나리오 클리어 축하합니다!'),'전시')
def walls(E):
    return [wall(E,0xd6697,8,140,'일본제일',G9,1,24),wall(E,0xd6b09,8,104,'우승','Galmuri14.ttf',9,26),wall(E,0xd6fc4,*WZ,'아쉽다',G11,2,25),wall(E,0xd741b,*WC,'클리어',G11,2,25)]
WZ=(8,168);WC=(32,48)
if __name__=='__main__':
    import sys
    from core import Rom
    E=Eng(Rom());menus(E);endings(E)
    for m in(0xd6fc4,0xd741b):
        im=maps.render(m);print(hex(m),'5행 경계',[y for y in range(1,224) if (im[y,:]==2).sum()>60],[x for x in range(1,256) if (im[:,x]==2).sum()>60])
    try: W=walls(E)
    except Exception as e: print('벽지 오류',e);W=[]
    E.solve()
    ims=[(hex(k),Image.fromarray(P4[E.rast(('m',k),0,0,32,28)])) for k in(0xd6478,0xd6697,0xd6922,0xd6b09,0xd6d75,0xd6fc4,0xd723c,0xd741b)]
    ims.append(('k',Image.fromarray(P4[np.vstack(KK)])))
    sheet([(n,i.resize((512,448),0)) for n,i in ims],OUT+'q1.png',3,1)
