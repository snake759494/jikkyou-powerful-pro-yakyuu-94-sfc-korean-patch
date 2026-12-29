import sys,os,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
from emu import Emu
from PIL import Image,ImageDraw
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=ROOT+'/out/'
def sheet(ims,path,cols=4,scale=1):
    """[(라벨,이미지)] 를 한 장으로 묶기"""
    w=max(i.width for _,i in ims)*scale;h=max(i.height for _,i in ims)*scale+12
    s=Image.new('RGB',(w*cols,h*((len(ims)+cols-1)//cols)),(40,0,40));d=ImageDraw.Draw(s)
    for k,(t,i) in enumerate(ims):
        x,y=k%cols*w,k//cols*h
        s.paste(i.resize((i.width*scale,i.height*scale),0),(x,y+12));d.text((x+2,y),str(t),fill=(255,255,0))
    s.save(path);return path
