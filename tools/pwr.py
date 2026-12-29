"""패스워드 왕복: 표시된 값(1CA4) → 입력 화면에서 같은 칸을 눌러 통과하는지. 틀린 값 대조 포함"""
import pwo0
from flow import *
def one(a):
    rom,bad,md=a;e,vals,im=pwo0.disp(rom,md,int(bad))
    if bad: vals=vals[:-1]+[(vals[-1]+1)%64]
    f=Emu(ROOT+rom);f.run(900)
    for _ in range(3): f.press('start',4,24);f.run(170)
    f.press('start',4,24);f.run(150);do(f,('down ' if md=='sc' else 'right ')+'a w120 a w90');x=y=0
    for v in vals:
        r,k=divmod(v,11)
        for c in (['down'] if r>y else ['up'])*abs(r-y)+(['right'] if k>x else ['left'])*abs(k-x)+['a']: f.press(c,4,14)
        x,y=k,r
    t=f.image();f.press('a',4,200);u=f.image();f.press('a',4,200)
    return [(rom[-5]+str(bad),im),('입력',t),('결과',u),('결과2',f.image())]
if __name__=='__main__':
    J=[(r,b,m) for m in('sc','pen') for r,b in(('/out/kor.sfc',False),('/out/kor.sfc',True),('/data/orig.sfc',False))]
    with P(6) as p: r=sum(p.map(one,J),[])
    for f in os.listdir(OUT):
        if f.startswith('_c'): os.remove(OUT+f)
    sheet(r,OUT+'q1.png',8,1)
