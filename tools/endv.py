"""엔딩 4종 강제 표시. $90=13, $16BE=종류, $1580=팀"""
from play import *
def go(a):
    n,team=a;e=Emu(ROOT+'/out/kor.sfc');e.run(2);e.load(open(OUT+'result.st','rb').read());e.run(2)
    def p(ad,v): e.wram[ad]=v&255;e.wram[ad+1]=v>>8
    p(0x16be,n);p(0x1580,team);p(0x90,12);p(0xa4,0);o=[]
    for k in range(120):
        e.run(30)
        if k in(1,3,5,8,12,18,25,40,60,80,100,119): o.append((f'{n}t{team}:{k}',e.image()))
    return o
if __name__=='__main__':
    with P(6) as p: r=list(p.map(go,[(0,0),(1,0),(1,2),(1,7),(2,0),(3,0)]))
    sheet([x for q in r for x in q],OUT+'q1.png',12,1)
