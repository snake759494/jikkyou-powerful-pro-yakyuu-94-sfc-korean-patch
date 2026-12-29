"""2bpp 문구 위젯 한글화"""
from core import *
import lists
G11='Galmuri11.ttf';GC='Galmuri11-Condensed.ttf';G9='Galmuri9.ttf';G7='Galmuri7.ttf'
def width(s,fn,gap,sp): return sum(sp if c==' ' else gl(c,fn)[0].shape[1] for c in s)+gap*(len(s)-1)
def fit(s,W):
    for fn,gap,sp in((G11,2,5),(G11,1,5),(G11,1,3),(GC,2,4),(GC,1,3),(G9,1,3),(G9,0,2)):
        if width(s,fn,gap,sp)<=W: return fn,gap,sp
    raise Exception('폭 초과 '+s)
def txt(s,W,x=None,al='l',fill=1,ol=2,h=16,base=13,force=None):
    """외곽선 글자 한 줄(높이 16)"""
    fn,gap,sp=force or fit(s,W-2-(x or 0))
    if fn==G9: base-=1
    m=np.zeros((h,W),bool);m[:,1:W-1]=line(s,W-2,h,fn,x0=x or 0,base=base,sp=sp,gap=gap,align=al)
    return np.where(m,fill,np.where(outline(m,False),ol,0)).astype(np.uint8)
def stack(*a): return np.vstack(a)
RES55=sorted({t&0x3ff for i in(186,187) for t in wid.cells(i)[2].values()})   # 옵션 전용 한자 → 공용 타일로 재활용
class Env2:
    """BG3 글자판: 원본 block1(0~FF) 보존, block2(0x100~)에 새 타일"""
    def __init__(s,r,b1,b2,keep,limit=0x280,free=()):
        s.r=r;s.T=[t for t in tiles(blk(ORIG,b1),2)];s.T+=[np.zeros((8,8),np.uint8)]*(256-len(s.T))
        s.T2=[t.copy() for t in tiles(blk(ORIG,b2),2)] if b2 else []
        s.limit=limit;s.b2=b2;n=len(s.T2);s.dirty=set()
        s.used=set(range(256))-set(free)-(set(RES55) if b1==0x55707 else set())
        for i in keep:
            for t in wid.cells(i)[2].values():
                k=t&0x3ff
                if k>=256: s.used.add(k)
        s.T+=s.T2+[np.zeros((8,8),np.uint8)]*(0x400-256-n)
        s.idx={}
        for k in sorted(s.used): s.reg(k)
        s.next=0;s.cnt=0
        s.free=[k for k in list(free)+list(range(0x100,limit)) if k not in s.used];s.first=len(s.free)
    def reg(s,k):
        a=s.T[k]
        for f,b in((0,a),(0x4000,a[:,::-1]),(0x8000,a[::-1]),(0xc000,a[::-1,::-1])): s.idx.setdefault(b.tobytes(),k|f)
    def tile(s,a):
        b=a.tobytes()
        if b not in s.idx:
            if not s.free: s.next+=1;return 0
            k=s.free.pop(0);s.T[k]=a.copy();s.reg(k);s.dirty.add(k)
        return s.idx[b]
    def put(s,i,im,attr=None):
        p,sz,w,h,c,v=wid.widget(i);ow=wid.cells(i)[2]
        if attr is None: attr=collections.Counter(t&0x3c00 for t in ow.values()).most_common(1)[0][0]
        assert im.shape==(h*8,w*8),(i,im.shape,w,h)
        cs={(x,y):s.tile(im[y*8:y*8+8,x*8:x*8+8])|attr for x in range(w) for y in range(h)}
        s.r.putwid(i,w,h,cs);return cs
    def block2(s):
        assert not s.next,f'타일 부족 {s.next}'
        n=max([k for k in s.dirty|s.used if k>=256],default=255)+1
        return untile(np.array(s.T[256:n]),2)
    def block1(s): return untile(np.array(s.T[:256]),2)
def newlist(r,old,add): r.post.append(lambda:_newlist(r,old,add))
def _newlist(r,old,add):
    """목록을 옮기고 항목 추가"""
    a=wid.B+old;e=a+2
    while r.d[e]!=0xff or r.d[e+1]==0x7f: e+=5
    b=bytes(r.d[a:e])+add+b'\xff\xff';k=r.wp;r.d[k:k+len(b)]=b;r.wp+=len(b)
    n=(k&0x7fff)|0x8000;c=0
    for j in range(0,0x20000):
        if ORIG[j]==0xa2 and ORIG[j+1]==old&255 and ORIG[j+2]==old>>8 and ORIG[j+3:j+7]==b'\x22\x4f\x99\x80':
            r.d[j+1]=n&255;r.d[j+2]=n>>8;c+=1
    for j in range(0x20000,0x40000):
        if ORIG[j]==0xa2 and ORIG[j+1]==old&255 and ORIG[j+2]==old>>8 and ORIG[j+3:j+7]==b'\x22\x4f\x99\x80':
            r.d[j+1]=n&255;r.d[j+2]=n>>8;c+=1
    assert c,hex(old);print('목록 이동',hex(old),c)
TEAMS=['야쿠르트/스왈로즈','요미우리/자이언츠','한신/타이거스','히로시마/도요 카프','요코하마/베이스타스','주니치/드래건스','세이부/라이온스','긴테쓰/버펄로스','오릭스/블루웨이브','후쿠오카 다이에/호크스','닛폰햄/파이터스','지바 롯데/마린스','센트럴 리그/올스타','퍼시픽 리그/올스타']
STAD=['메이지 진구 구장','도쿄 돔','고시엔 구장','히로시마 시민 구장','요코하마 스타디움','나고야 구장','세이부 라이온스 구장','후지이데라 구장','그린 스타디움 고베','후쿠오카 돔','지바 마린 스타디움']
SCN=['승부처','투아웃 만루','소모전','맹우의 오기','구원 에이스 등판','대역전','주자를 진루시켜라','홈 송구','수비도 공격도','작전은?','기술 대 기술','죽음의 마라톤']
SCS=['15회말 수비/2-1','9회말 공격/6-3','9회말 수비/3-2','10회말 수비/4-3','9회말 공격/5-4','7회말 공격/10-2','9회말 공격/1-0','9회말 수비/1-0','9회초 공격/0-1','9회말 공격/3-2','9회말 수비/4-3','10회초 공격/2-2']
ABB='야거한히요주세긴오다닛롯센퍼'
POS={71:'이',62:'DH',63:'횡',68:'투',69:'삼',70:'우',61:'양',64:'상',65:'하',66:'내',67:'중',72:'포',73:'좌',74:'유'}
KEEPALL=[i for i in range(wid.N)]
def two(a,b,W,x=0,x2=None,al='l'): return stack(txt(a,W,x,al),txt(b,W,x if x2 is None else x2,al))
def menus(r):
    """메뉴 환경들"""
    # 팀 선택
    e=Env2(r,0x55707,0x55f7d,[])
    e.put(145,txt('팀을 선택하세요',176,al='c'))
    for i,t in enumerate(TEAMS):
        a,b=t.split('/');e.put(146+i,two(a,b,104,0 if len(a)>6 else 14))
    print('팀 글자 타일',len(e.dirty));r.putblk(0x55f7d,e.block2())
    # 구장
    e=Env2(r,0x55707,0x565c0,list(range(176,184))+[236])
    e.put(160,txt('구장을 선택하세요',160,al='c'))
    for i,t in enumerate(STAD): e.put(161+i,txt(t,128,al='c'))
    e.put(172,two('좌우','중앙',48,al='c'));e.put(173,txt('천연잔디',48,al='c'));e.put(174,txt('인조잔디',48,al='c'))
    print('구장 타일',len(e.dirty));r.putblk(0x565c0,e.block2())
    # 옵션
    e=Env2(r,0x55707,None,[])
    e.put(184,txt('1경기 (전 5경기)',128,al='c'));e.put(185,txt('3경기 (전 15경기)',128,al='c'))
    e.put(186,two('주루','수비',32,al='c'));e.put(187,txt('난도',32,al='c'));e.put(188,two('에러','바람',48,al='c'));e.put(189,two('이닝','콜드',64,al='c'))
    e.put(191,txt('수동',80,al='c'));e.put(192,txt('자동',80,al='c'))
    for i,t in((193,'쉬움'),(194,'보통'),(195,'어려움')): e.put(i,txt(t,48,al='c'))
    e.put(196,txt('없음',32,al='c'));e.put(197,txt('있음',32,al='c'))
    for i,n in enumerate((1,3,6,9)): e.put(198+i,txt(f'{n}회',32,al='c'))
    for n in range(1,11): e.put(201+n,txt(f'{n}점',32,al='c'))
    e.put(243,txt('경기 수',48,al='c'))
    print('옵션 타일',len(e.dirty));a=r.alloc(comp(e.block2(),0));q=bytes([0x00,0x48])+r.ptr3(a,0)
    newlist(r,0x812e,q);newlist(r,0x813b,q)
    # 시나리오
    e=Env2(r,0x55707,0x3eeec,[]);e.free=[k for k in e.free if not 0x1f8<=k<0x200];e.first=len(e.free)   # 상대팀 이름이 실시간으로 올라오는 자리
    def num(i): return f'{i+1}.'
    for i in range(12):
        im=np.zeros((16,168),np.uint8);im[:,:28]=txt(num(i),28,al='r');im[:,32:]=txt(SCN[i],136);e.put(445+i*2,im)
        a,b=SCS[i].split('/');im=np.zeros((16,160),np.uint8);im[:,:104]=txt(a,104,2);im[:,104:]=txt(b,56,al='c');e.put(446+i*2,im)
    # 화면에 깔린 문구(BG3 맵 afd7b)
    g=bytearray(blk(ORIG,0xafd7b))
    def mp(x,y,im):
        h,w=im.shape[0]//8,im.shape[1]//8
        for j in range(h):
            for i in range(w):
                o=((y+j)*32+x+i)*2;at=wid_attr(g,x,y,w,h);t=e.tile(im[j*8:j*8+8,i*8:i*8+8])|at;g[o:o+2]=int(t).to_bytes(2,'little')
    def wid_attr(g,x,y,w,h): return collections.Counter((g[((y+j)*32+x+i)*2+1]&0x3c)<<8 for j in range(h) for i in range(w) if (g[((y+j)*32+x+i)*2]|(g[((y+j)*32+x+i)*2+1]&3)<<8)).most_common(1)[0][0]
    mp(4,7,txt('시나리오를 선택하세요',192,al='c'));mp(4,22,txt('대',16));mp(10,22,txt('전',16));mp(14,22,txt('난도',32))
    r.putblk(0xafd7b,g)
    for i,q in enumerate(('주니치','거인','롯데','긴테쓰','한신','다이에','오릭스','닛폰햄','히로시마','요코하마','세이부','야쿠르트')):   # 상대팀 (압축 안 된 2bpp)
        im=txt(q,32,al='c') if len(q)<4 else (lambda m:np.where(m,1,np.where(outline(m,False),2,0)).astype(np.uint8))(line(q,32,16,G7,base=12,gap=0,sp=0));a_=0xdeee5+i*128 if i<9 else 0xaf31c+(i-9)*128;r.d[a_:a_+128]=untile(np.array([im[y:y+8,x:x+8] for y in(0,8) for x in range(0,32,8)]),2)
    print('시나리오 타일',len(e.dirty));e34=e;r.putblk(0x3eeec,e.block2())
