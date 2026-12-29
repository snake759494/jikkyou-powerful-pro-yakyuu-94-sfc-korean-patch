"""2bpp: 포지션, 패스워드, 스태프롤, 경기"""
from text2 import *
def orig(i,b1,b2):
    T=list(tiles(blk(ORIG,b1),2));T+=[np.zeros((8,8),np.uint8)]*(256-len(T))+list(tiles(blk(ORIG,b2),2))
    w,h,d=wid.cells(i);im=np.zeros((h*8,w*8),np.uint8)
    for (x,y),t in d.items():
        a=T[t&0x3ff] if t&0x3ff<len(T) else np.zeros((8,8),np.uint8)
        if t&0x4000:a=a[:,::-1]
        if t&0x8000:a=a[::-1]
        im[y*8:y*8+8,x*8:x*8+8]=a
    return im
def one(c,W=16,fn=G11,base=13):
    m=np.zeros((16,W),bool);g,t=gl(c,fn);x=(W-g.shape[1])//2;m[base-t:base-t+g.shape[0],x:x+g.shape[1]]=g
    return np.where(m,1,np.where(outline(m,False),2,0)).astype(np.uint8)
def shadow(m):
    p=np.pad(m,((1,0),(1,0)));return (p[:-1,1:]|p[1:,:-1]|p[:-1,:-1])&~m
def box(s,W=32,fn=None):
    im=np.full((16,W),3,np.uint8);im[0]=im[15]=2;im[:,0]=im[:,W-1]=2
    im[0,0]=im[0,-1]=im[15,0]=im[15,-1]=0;im[1,1]=im[1,-2]=im[14,1]=im[14,-2]=2
    m=np.zeros((16,W),bool);n=len(s)
    for c,(x0,x1) in zip(s,((3,16),(16,29)) if n==2 else ((2,11),(11,20),(20,29))):
        g,t=gl(c,G11)
        if g.shape[1]>x1-x0-(n==3): g,t=gl(c,GC)
        x=x0+(x1-x0-g.shape[1])//2;m[13-t:13-t+g.shape[0],x:x+g.shape[1]]|=g
    im[shadow(m)]=2;im[m]=1;return im
def bul(s):
    pass
KANA='아이우에오하히후헤호','가기구게고마미무메모','사시스세소라리루레로','다디두데도야유요와워','나니누네노응'
STAFF=['스태프','프로그래머','아카다 이사오','도요하라 고지','니시카와 나오키','그래픽','디자이너','후지오카 겐지','마쓰다 히토시','사운드','이카리코 마사히로','이노우에 히데토','비주얼','스미다 히로미','요시모토 가요','사이토 고스케','장내 방송','마쓰다 지사','협력','기노시타 구니아키','나가에 가쓰야','다하라 가쓰노부','다케노우치 유지','실황',None,'스포츠 아나운서','아베 노리유키']
def pw(r):
    e=Env2(r,0x55707,0x571ee,list(range(256,268))+[278,289,300,311,318,319])
    for k,row in zip((268,279,290,301,312),KANA):
        for j,c in enumerate(row): e.put(k+j,one(c))
    print('패스워드',len(e.dirty));r.putblk(0x571ee,e.block2())
def staff(r):
    B=(0x9eb22,0x9f6cb);keep=list(range(506,514))+[503,541]
    use=lambda ids:{t&0x3ff for i in ids for t in wid.cells(i)[2].values()}
    k=use(keep);free=sorted(t for t in use([i for i in range(479,544) if not 506<=i<517]) if t<256 and t not in k and t)
    e=Env2(r,*B,keep,free=free)
    for j,s in enumerate(STAFF):
        if s is None: continue
        i=479+j;o=np.vstack([orig(i,*B),orig(i+38,*B)]);W=o.shape[1]
        ball=j in(0,1,5,9,12,16,18,23)
        im=np.zeros_like(o)
        if ball: im[:,:16]=o[:,:16];im[:,W-16:]=o[:,W-16:];im[:,17:W-17]=txt(s,W-34,al='c')
        elif j in(18,25) or not (2<=j<=26) or j in(6,): im=txt(s,W,al='c' if j==6 else 'l')
        else: im=txt(s,W,force=(GC,2,4))
        for q,part in((i,im[:8]),(i+38,im[8:])): e.put(q,part)
    print('스태프',len(e.dirty),'남음',len(e.free));r.putblk(0x9f6cb,e.block2());r.putblk(0x9eb22,e.block1())
RES={12:'삼진',13:'안타',14:'2루타',15:'3루타',16:'홈런',17:'범타',18:'희타',19:'사사구',20:'희비',21:'병살',22:'삼중살',23:'낫아웃',24:'실책',249:'강타',250:'전진'}
PIT={37:'체인지업',38:'직구',39:'슬라이더',40:'커브',41:'싱커',42:'슛',43:'스크루',44:'포크',45:'너클',46:'팜',47:None}
def game(r):
    B=(0x4183c,0x423bb);req=list(RES)+[10,11,26,27,28,86,87]+[i for i in PIT if PIT[i]]+list(range(61,75))
    use=lambda ids:{t&0x3ff for i in ids for t in wid.cells(i)[2].values()}
    other=[i for i in list(range(0,94))+list(range(368,370))+list(range(374,395)) if i not in req]
    k=use(other);cand=use(req);free=sorted(t for t in cand if t<256 and t not in k and t)
    g=Env2(r,*B,other,limit=0x140,free=free)
    ob=tiles(blk(ORIG,B[1]),2)
    for t in set(range(0x100,0x140))-cand:
        if ob[t-256].any(): g.used.add(t);g.reg(t)
    hi=[t for t in g.free if t>=256 and t not in g.used];lo=[t for t in free]
    g.free=[]
    p=Env2(r,0x55707,0x56f1e,[],limit=0x180)
    # 팀 약자·포지션 공용 위젯: 두 글자판의 같은 번호에 그림 (빈 타일 공유)
    com=[t for t in hi if t not in p.used]+[t for t in RES55 if t in lo];lo=[t for t in lo if t not in com];p.free=[t for t in p.free if t not in com]
    seen={}
    for n,i in enumerate(range(61,75)):
        A=one(ABB[n]);C=txt('DH',16) if POS[i]=='DH' else one(POS[i])
        cs={}
        for x in(0,1):
            for y in(0,1):
                a=A[y*8:y*8+8,x*8:x*8+8];c=C[y*8:y*8+8,x*8:x*8+8];key=a.tobytes()+c.tobytes()
                if key not in seen:
                    ia=g.idx.get(a.tobytes());ic=p.idx.get(c.tobytes())
                    if ia is not None and ia==ic: seen[key]=ia
                    else:
                        t=com.pop(0) if com else None
                        if t is None: raise Exception('공용 타일 부족')
                        seen[key]=t;g.T[t]=a.copy();p.T[t]=c.copy();g.dirty.add(t);p.dirty.add(t);g.reg(t);p.reg(t);g.used.add(t);p.used.add(t)
                cs[x,y]=seen[key]|0x2000
        r.putwid(i,2,2,cs)
    # 공통 확장 포지션(327~)
    for i,c in {327:'투',328:'포',329:'일',330:'이',331:'삼',332:'유',333:'좌',334:'중',335:'우',336:'DH',337:'내',338:'외',339:'양',341:'상',372:'횡',373:'하'}.items():
        p.put(i,txt('DH',16) if c=='DH' else one(c))
    for i in (82,83,84,85): p.put(i,orig(i,0x55707,0x56f1e))
    print('포지션 여유',len(p.free),'공용',len(com));r.putblk(0x55707,p.block1());r.putblk(0x56f1e,p.block2())
    g.free=lo+com
    for i,s in RES.items(): g.put(i,box(s))
    g.put(10,txt('회초',24,al='c'));g.put(11,txt('회말',24,al='c'))
    g.put(26,one('홈',8,G7,12));g.put(27,one('구'));g.put(28,one('타'))
    for i,s in PIT.items():
        if not s: continue
        o=orig(i,*B);W=o.shape[1];m=np.zeros((8,W),bool);m[:,:W-1]=line(s,W-1,8,G7,base=7,sp=3,gap=1,align='l')
        o[:8]=np.where(m,1,np.where(shadow(m),2,0));g.put(i,o)
    for i,L,X in((86,('대타','대주자'),32),(87,('투수교체','수비교체'),16)):
        o=orig(i,*B);o[8:56,18:88]=2
        for j,s in enumerate(L):
            m=line(s,72,16,pitch=16,base=13);q=o[8+j*24:24+j*24,X:X+72];q=q[:,:m.shape[1]];m=m[:,:q.shape[1]]
            q[outline(m)]=3;q[m]=1
        g.put(i,o)
    print('경기 여유',len(g.free),'부족',g.next);r.putblk(0x423bb,g.block2());r.putblk(0x4183c,g.block1())
if __name__=='__main__':
    r=Rom();game(r);pw(r);staff(r)
