from core import *
import text2,text2b,names_ko,graph2,g4t,g4e,spr2,title
if __name__=='__main__':
    r=Rom();text2.menus(r);text2b.game(r);text2b.pw(r);text2b.staff(r);names_ko.build(r);graph2.judge(r);graph2.popups(r)
    E=g4t.Eng(r);g4t.menus(E);g4e.endings(E);g4e.walls(E);E.solve();E.write();spr2.sprites(r).write();title.title(r)
    print('위젯 끝',hex(r.wp),'확장 끝',hex(r.p));r.save(OUT+'kor.sfc')
