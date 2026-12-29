"""관전 1이닝 경기를 여러 시드로 병렬 진행. play.py rom 프레임 시드..."""
from lib import *
import numpy as np,time
from concurrent.futures import ProcessPoolExecutor as P
def boot(rom):
    e=Emu(ROOT+{'-':'/data/orig.sfc','k':'/out/kor.sfc'}[rom]);e.run(900)
    for _ in range(3): e.press('start',4,24);e.run(170)
    e.press('start',4,24);e.run(150);return e
def do(e,s):
    for c in s.split():
        k,_,m=c.partition('*')
        for _ in range(int(m or 1)):
            if k[0]=='w': e.run(int(k[1:]))
            else: e.press(k,4,24)
def outcount(im):   # 하늘색 띠가 있는 투타 화면인지
    a=np.asarray(im.convert('RGB')).astype(int);return abs(a[61:63]-a[61:63].mean((0,1))).mean()<12
def go(a):
    rom,seed,N=a;t0=time.time();e=boot(rom);o=[];do(e,'a w120 down*3 a w120 down*6 right w10 down*2 w20 a w240 up*2 w30');o.append((f'{seed}m',e.image()));do(e,'a w120');e.run(seed*13);do(e,'a w60 a w120 a w120 a w120 a w120 a w100')
    k=0;prev=0
    for i in range(N//40):
        e.run(40);im=e.image()
        if i%8==7: e.press('a' if i%16==7 else 'start' if 0 else 'a',4,6)
        s=outcount(im);k=0 if s else k+1
        if not s and k in(1,3,6,10,15,21): o.append((f'{seed}:{i}',im))
    open(OUT+f'g{seed}.st','wb').write(e.save());return o
if __name__=='__main__':
    t=time.time();N=int(sys.argv[2]);ss=list(map(int,sys.argv[3:]))
    with P(min(6,len(ss))) as p: r=list(p.map(go,[(sys.argv[1],s,N) for s in ss]))
    print([len(x) for x in r],round(time.time()-t))
    import pickle
    for s,x in zip(ss,r): pickle.dump([(n,np.asarray(i.convert('RGB'))) for n,i in x],open(OUT+f'p{s}.pk','wb'))
    for s,x in zip(ss,r): sheet([(n,i.resize((192,168))) for n,i in x][:64],OUT+f'p{s}.png',8,1)
