"""코나미 LZ 추정 해제기. 앞 2바이트=압축 길이"""
def dec(rom,off,maxn=0x20000):
    n=rom[off]|rom[off+1]<<8; end=off+n; p=off+2; o=bytearray(); buf=bytearray(1024); w=0x3df
    def put(b):
        nonlocal w
        o.append(b); buf[w]=b; w=(w+1)&1023
    while p<end and len(o)<maxn:
        c=rom[p]; p+=1
        if c<0x80:
            pos=((c&3)<<8)|rom[p]; p+=1
            for _ in range((c>>2)+2): put(buf[pos]); pos=(pos+1)&1023
        elif c<0xa0:
            for _ in range(c&31): put(rom[p]); p+=1
        elif c<0xc0:
            for _ in range((c&31)+2): put(0); put(rom[p]); p+=1
        elif c<0xe0:
            for _ in range((c&31)+2): put(rom[p])
            p+=1
        elif c<0xff:
            for _ in range((c&31)+2): put(0)
        else:
            for _ in range(rom[p]+2): put(0)
            p+=1
    return bytes(o),p
