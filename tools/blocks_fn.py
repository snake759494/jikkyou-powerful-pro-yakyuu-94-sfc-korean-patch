from klz import dec
def blk(rom,o):
    n=(rom[o]|rom[o+1]<<8)&0x7fff
    return dec(bytes([n&255,n>>8])+rom[o+2:o+n],0)[0]
