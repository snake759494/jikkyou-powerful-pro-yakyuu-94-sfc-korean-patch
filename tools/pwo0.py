from flow import *
def disp(rom,md,tag=0):
    d=bytearray(open(ROOT+rom,'rb').read());i=d.find(A);d[i+5]=0x80;p=OUT+f'_c{rom[-5]}{md}{tag}.sfc';open(p,'wb').write(d)
    e=Emu(p);e.run(900)
    for _ in range(3): e.press('start',4,24);e.run(170)
    e.press('start',4,24);e.run(150);do(e,MD[md]);w=e.wram
    for i in range(600):
        e.run(20)
        if w[0x90]==5: w[0xaa]=w[0x1d3a];w[0xac]=1;w[0x156f]=3;w[0x157f]=1
        if w[0x90]==6 and w[0x92]==(19 if md=='sc' else 29): e.run(200);break
        if i%8==7:
            if w[0x90]==6 and w[0x92]==9: e.press('down',4,16)
            e.press('a',4,6)
    n=9 if md=='sc' else 20;b=bytes(w);v=[b[0x1ca4+i*2] if md=='sc2' else b[0x1ca4+i] for i in range(40)]
    print(rom[-5],md,b[0x1ca4:0x1cd0].hex(' '))
    return e,v[:n],e.image()
