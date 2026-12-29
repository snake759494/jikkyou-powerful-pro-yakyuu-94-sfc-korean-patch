"""모드 진입 → 첫 타석 뒤 경기 종료(시험용 롬) → 이후 화면 변화 수집. flow.py 프레임/30 모드:원정점수:홈점수[:키=값..]"""
from play import *
MD={'pen':'right a w120 down a w120 a w90 a w90 a w120','sc':'down a w120 down a w120 a w120 a w120','vs':'a w120 a w90 a w90 a w90 a w90 a w90 a w90'}
import os as _o
LIM=int(_o.environ.get('LIM','2'))
FROM=int(_o.environ.get('FROM','0'))
A=bytes.fromhex('a5b4c90300b0034ceebc')
def mk():
    d=bytearray(open(ROOT+'/out/kor.sfc','rb').read());i=d.find(A);d[i+5]=0x80;open(OUT+'_flow.sfc','wb').write(d)
def diff(a,b): return (np.abs(a.astype(int)-b.astype(int)).max(2)>40).mean()
def go(a):
    md,hs,vs,N,pk=a;e=Emu(OUT+'_flow.sfc');e.run(900)
    for _ in range(3): e.press('start',4,24);e.run(170)
    e.press('start',4,24);e.run(150);do(e,MD[md]);o=[];seen=[];cnt={};age=0;pk0=None;w=e.wram;last=None;st=[]
    for i in range(N):
        e.run(30);s=w[0x90]
        if not st or st[-1][1:]!=(s,w[0x92]) and s>=6 or st[-1][1]!=s: st.append((i,s,w[0x92]))
        if s==5: w[0xaa]=w[0x1d3a] if hs!=vs else max(w[0x1fa8]-1,w[0x1d3a]);w[0xac]=1;w[0x156f]=hs;w[0x157f]=vs
        for k,v in pk: w[k]=v
        key=(s,w[0x92],w[0x16be] if s in(13,14) else 0);age=age+1 if key==pk0 else 0;pk0=key
        if (s>=6 and w[0x92] not in(3,12,15) or s==1 and any(x[1]>=6 for x in st)) and age in(1,3,8,20) and cnt.get((key,age),0)<LIM:
            im=np.asarray(e.image().convert('RGB'))
            if im.mean()>8 and i>=FROM and not any(diff(im,q)<.03 for q in seen[-40:]): o.append((f'{md}{hs}-{vs}:{i}s{s}.{w[0x92]}',im));seen.append(im);cnt[key,age]=cnt.get((key,age),0)+1
        if i%5==4:
            if s==6 and w[0x92]==9: e.press('down',4,16)
            e.press('a',4,6)
    return st,o
if __name__=='__main__':
    mk();N=int(sys.argv[1]);js=[]
    for x in sys.argv[2:]:
        q=x.split(':');js.append((q[0],int(q[1]),int(q[2]),N,[(int(z.split('=')[0],16),int(z.split('=')[1])) for z in q[3:]]))
    with P(6) as p: r=list(p.map(go,js))
    for s,_ in r: print(s[-30:])
    sheet([(n,Image.fromarray(i)) for s,o in r for n,i in o][:64],OUT+'q1.png',8,1)
