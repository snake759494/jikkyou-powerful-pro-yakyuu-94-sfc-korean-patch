"""여러 화면을 병렬로 훑어 촬영: walk.py k|- 이름..."""
from lib import *
from concurrent.futures import ProcessPoolExecutor as P
S={'conB':'down*2 a w120 a w60 p down a w60 p right w20 p down w20 p',
'pit':'a w120 a w90 a w90 a w90 a w90 right a w60 p a w60 p',
'opt2':'a w120 down*3 a w120 right w20 down right w20 down right w20 p down right w20 down right w20 down right w20 down right w20 p right w20 up right w20 up right w20 up right w20 up right w20 p right w20 down right w20 down right w20 down right w20 p',
'pwin':'down a w120 a w90 a w20 right a down a down a down a down a left a p',
'camp2':'down right a w120 a w120 p a w200 p w200 p',
'camp3':'down right a w120 a w120 right a w200 p w200 p','camp4':'down right a w120 a w120 down a w200 p w200 p','camp5':'down right a w120 a w120 down right a w200 p w200 p',
'pgame':'right a w120 down a w120 a w90 a w90 a w120 p a w200 p',
 # 이름: 메뉴 상태에서의 조작
'scn2':'down a w120 down a w120 a w120 right*2 w20 p down w20 p left w20 p left w20 p right*3 w20 p down w20 p left w20 p left w20 p left w20 p',
'main':'w60 p','con':'down*2 a w120 p','vs1':'a w120 p a w90 p','vsopt':'a w120 down*3 a w120 p',
'ord':'a w120 a w90 a w90 a w90 a w90 p right a w60 p left down a w60 p','sel':'a w120 a w90 a w90 a w90 a w90 down a w60 p down a w60 p','def':'a w120 a w90 a w90 a w90 a w90 down right a w60 p down a w60 p',
'dh':'a w120 a w90 a w90 p a w90 p down w20 p',
'scn':'down a w120 p down a w120 p a w120 p','pw':'down a w120 a w90 p','snd':'down*2 right a w120 p down a w30 p','camp':'down right a w120 p','pen':'right a w120 p down a w120 p a w90 p a w90 p'}
def go(a):
    rom,n=a;e=Emu({'-':ROOT+'/data/orig.sfc','k':ROOT+'/out/kor.sfc'}[rom]);e.run(900)
    for _ in range(3): e.press('start',4,24);e.run(170)
    e.press('start',4,24);e.run(150);o=[]
    for c in S[n].split():
        k,_,m=c.partition('*')
        for _ in range(int(m or 1)):
            if k[0]=='w': e.run(int(k[1:]))
            elif k=='p': o.append((n,e.image()))
            else: e.press(k,4,24)
    return o
if __name__=='__main__':
    ns=sys.argv[2:] or list(S)
    with P(6) as p: r=sum(p.map(go,[(sys.argv[1],n) for n in ns]),[])
    sheet(r,OUT+'walk.png',5)
