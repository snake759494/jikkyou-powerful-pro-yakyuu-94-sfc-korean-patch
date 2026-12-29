"""타일맵 조각(위젯) 표"""
import struct,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom=open(ROOT+'/data/orig.sfc','rb').read()
B=0x30000-0x8000
def w16(a): return rom[a]|rom[a+1]<<8
N=(0x9a4d-0x93ed)//3
def widget(i):
    a=B+0x93ed+i*3; p=w16(a); s=rom[a+2]
    v=w16(B+0x9a4d+s*2); lo=v&255; hi=v>>8
    if v&0x8000: col=1; w=lo; h=(hi&0x7f)//2     # 세로 우선
    else: col=0; w=lo//2; h=hi
    return p,s,w,h,col,v

def cells(i):
    """(열,행)->타일워드"""
    p,s,w,h,col,v=widget(i);a=B+p;d={}
    for k in range(w*h):
        x,y=(k//h,k%h) if col else (k%w,k//w)
        d[x,y]=w16(a+k*2)
    return w,h,d
