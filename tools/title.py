"""타이틀 오른쪽 여백의 작은 한글 자막 (모드3 BG1 8bpp)"""
from core import *
from text2 import G9
def title(r):
    W,H=48,48;im=np.zeros((H,W),np.uint8);m=np.zeros((H,W),bool)
    for i,s in enumerate(('실황','파워풀','프로야구',"'94")): m[:,1:W-3]|=line(s,W-4,H,G9,base=10+i*12,gap=1,sp=2)
    o=outline(m,True);im[o]=163;im[m]=241
    b=bytearray(blk(ORIG,0xb3ff8));b+=bytes(0x1280-len(b));g=bytearray(blk(ORIG,0xceee5));n=0x24a
    for y in range(6):
        for x in range(6):
            t=im[y*8:y*8+8,x*8:x*8+8]
            if not t.any(): continue
            q=bytearray(64)
            for j in range(8):
                for p in range(8): q[(p//2)*16+j*2+(p&1)]=sum(((int(t[j][k])>>p)&1)<<(7-k) for k in range(8))
            b+=q;k=((14+y)*32+26+x)*2;assert g[k:k+2]==b'\0\0';g[k:k+2]=n.to_bytes(2,'little');n+=1
    assert n<=0x280;r.putblk(0xb3ff8,b);r.putblk(0xceee5,g)
