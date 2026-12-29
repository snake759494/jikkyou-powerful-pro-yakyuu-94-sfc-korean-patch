"""선수 이름: 팀별 56칸 한글 글꼴(ROM 직접 전송) + 명단 번호 교체"""
from text2 import *
from text2b import one
from roster import ROSTER
b85=0x28000-0x8000
def rec(t): return b85+wid.w16(b85+0x88ff+t*2)
def nm(s):
    """4글자 이상 이름 48x16"""
    for fn,gap in((G11,1),(GC,1),(GC,0),(G9,1),(G9,0),(G7,1)):
        if width(s,fn,gap,3)<=46: break
    m=np.zeros((16,48),bool);m[:,1:47]=line(s,46,16,fn,gap=gap,base=13 if fn in(G11,GC) else 12 if fn==G9 else 11)
    return np.where(m,1,np.where(outline(m,False),2,0)).astype(np.uint8),fn,gap
def build(r):
    tab=[];st=collections.Counter()
    for t in range(14):
        slots=[];ix={}
        def slot(a):
            k=a.tobytes()
            if k not in ix: ix[k]=len(slots);slots.append(a)
            return ix[k]
        for i,s in enumerate(ROSTER[t]):
            if len(s)<=3:
                q=[None,s,None] if len(s)==1 else [s[0],None,s[1]] if len(s)==2 else list(s)
                v=[255 if c is None else slot(one(c)) for c in q]
            else:
                im,fn,gap=nm(s);st[len(s),fn,gap]+=1;v=[slot(im[:,k:k+16]) for k in(0,16,32)]
            a=rec(t)+i*16;r.d[a:a+3]=bytes(v)
        assert len(slots)<=56,(t,len(slots))
        T=np.zeros((224,8,8),np.uint8)
        for n,a in enumerate(slots):
            b=(n>>3)*32+(n&7)*2
            T[b]=a[:8,:8];T[b+1]=a[:8,8:];T[b+16]=a[8:,:8];T[b+17]=a[8:,8:]
        tab.append(r.alloc(untile(T,2)))
    print('이름 글꼴',dict(st))
    A=','.join('$%04X'%(a&0x7fff|0x8000) for a in tab);K=','.join('$%04X'%(0xc0|(a>>15)&0x3f) for a in tab)
    h,S=r.asm(f""".a16
.x16
 lda $7E0000,x
 asl A
 tax
 lda L_K,x
 sta $10
 lda L_A,x
 ldx #$0E00
 ldy #$4C00
 jsl $808DBC
 rtl
one:
 phx
 ldx $24
 lda $7E0000,x
 asl A
 tax
 lda L_A,x
 sta $24
 lda L_K,x
 sta $10
 plx
 rtl
L_A: .dw {A}
L_K: .dw {K}
""")
    d=r.d;j=lambda a:bytes([0x22,a&255,(a>>8)&255,a>>16])
    assert d[0x5c2e:0x5c33]==bytes.fromhex('0aaabd9b8b') and d[0x5c84:0x5c89]==bytes.fromhex('a97e008510') and d[0x5a0b:0x5a10]==bytes.fromhex('a97e008510')
    d[0x5c2e:0x5c34]=bytes.fromhex('bb9f00007e6b')
    d[0x5c84:0x5c89]=j(h)+b'\x6b'
    d[0x5a0b:0x5a10]=j(S['one'])+b'\xea'
