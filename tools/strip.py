"""구간을 16타일 폭 세로띠로 나눠 그리기: strip.py 이름 bpp 띠높이(타일) 구간/블록...  (블록은 =주소)"""
from lib import *
import numpy as np
from klz import dec
from blocks_fn import blk
PAL=np.array([(0,0,40),(255,255,255),(200,200,200),(150,150,150),(255,80,80),(255,160,0),(255,255,0),(0,200,0),(0,220,220),(60,120,255),(180,80,255),(255,120,200),(140,80,20),(90,90,90),(0,100,60),(120,0,0)],np.uint8)
rom=open(ROOT+'/data/orig.sfc','rb').read()
def tiles(d,bpp):
    ts=bpp*8;n=len(d)//ts;a=np.frombuffer(d[:n*ts],np.uint8).reshape(n,ts)
    b=np.unpackbits(a,axis=1).reshape(n,ts,8).astype(np.uint8)
    if bpp==1: return b
    r=np.zeros((n,8,8),np.uint8)
    for p in range(bpp): r|=b[:,(p//2)*16+(p&1):(p//2)*16+16:2]<<p
    return r
def draw(d,bpp,w=16):
    t=tiles(d,bpp);n=len(t);h=(n+w-1)//w;im=np.zeros((h*8,w*8),np.uint8)
    for i in range(n): im[i//w*8:i//w*8+8,i%w*8:i%w*8+8]=t[i]
    if bpp==2: im=im*1
    return Image.fromarray(PAL[im])
if __name__=='__main__':
    name,bpp,H=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);ims=[]
    for s in sys.argv[4:]:
        if s[0]=='=':
            o=int(s[1:],16);d=blk(rom,o);step=16*bpp*8*H
            for k in range(0,len(d),step): ims.append((f'{o:06x}+{k:x}',draw(d[k:k+step],bpp)))
        else:
            a,b=[int(x,16) for x in s.split('-')];step=16*bpp*8*H
            for k in range(a,b,step): ims.append((f'{k:06x}',draw(rom[k:min(b,k+step)],bpp)))
    cols=int(os.environ.get('C','12'));sheet(ims,OUT+name+'.png',cols,int(os.environ.get('S','1')));print(name,len(ims))
