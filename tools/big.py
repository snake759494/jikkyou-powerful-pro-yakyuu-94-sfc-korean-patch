"""굵은 그림 글자"""
from core import *
import glob
FN={k:next(iter(glob.glob(BD+f'NanumSquareNeo*{k}*.ttf')),None) for k in('eHv','dEb','cBd','bRg')}
FN['HE']=next(iter(glob.glob(BD+'*EB.ttf')),None);FN['HB']=next(iter(glob.glob(BD+'SeoulHangang*B.ttf')),None)
_b={}
def body(f):
    if f not in _b:
        F=font(FN[f],160);bs=[F.getbbox(c,anchor='ls') for c in '홈뽑를빼많']
        _b[f]=(F,min(b[1] for b in bs),max(b[3] for b in bs))
    return _b[f]
def glyph(c,w,h,f,th=.5):
    """글자 하나를 w×h 칸에 (몸통 기준 높이, 잉크 기준 폭)"""
    F,t,b=body(f);x0,y0,x1,y1=F.getbbox(c,anchor='ls')
    if not('가'<=c<='힣') and c not in '.,-·': t2,b2=y0,y1
    else: t2,b2=t,b
    if y1<=y0: return np.zeros((h,w),bool)
    im=Image.new('L',(x1-x0,b2-t2));ImageDraw.Draw(im).text((-x0,-t2),c,font=F,fill=255,anchor='ls')
    return np.array(im.resize((w,h),Image.BOX))>=255*th
def text(s,w,h,f='eHv',gap=1,maxr=1.12,th=.42,sp=.45,al='c'):
    """w×h 상자에 맞춘 마스크. 글자 폭 비율은 maxr(높이 대비)까지"""
    F,t,b=body(f);k=h/(b-t);ws=[]
    for c in s:
        x0,_,x1,_=F.getbbox(c,anchor='ls');ws.append(sp*h if c==' ' else (x1-x0)*k)
    g=gap*(len(s)-1);tot=sum(ws);r=min((w-g)/tot,maxr)
    m=np.zeros((h,w),bool);W=[max(2,int(round(q*r))) for q in ws]
    while sum(W)+g>w: W[W.index(max(W))]-=1
    x={'c':(w-sum(W)-g)//2,'l':0,'r':w-sum(W)-g}[al]
    for c,q in zip(s,W):
        if c!=' ': m[:,x:x+q]|=glyph(c,q,h,f,th)
        x+=q+gap
    return m
def dil(m,n=1,diag=True):
    for _ in range(n): m=m|outline(m,diag)
    return m
def place(H,W,m,x,y):
    o=np.zeros((H,W),bool);o[y:y+m.shape[0],x:x+m.shape[1]]=m;return o
def bbox(m):
    ys,xs=np.where(m);return xs.min(),ys.min(),xs.max()+1,ys.max()+1
