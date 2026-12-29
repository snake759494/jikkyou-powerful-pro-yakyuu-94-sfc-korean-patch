"""미니 65816 어셈블러: 피연산자 폭은 자릿수로 결정 ($12 / $1234 / $123456), #은 .a8/.a16/.x8/.x16"""
import re
from dis65 import OPS,SIZE
ENC={(m,o):k for k,(m,o) in OPS.items()}
def assemble(src,org,syms=None):
    S=dict(syms or {})
    lines=[]
    for raw in src.split('\n'):
        l=raw.split(';')[0].rstrip()
        if not l.strip(): continue
        lines.append(l)
    def ev(e,S,final):
        e=re.sub(r'\$([0-9A-Fa-f]+)',lambda m:str(int(m.group(1),16)),e)
        def f(m):
            if m.group() in S: return str(S[m.group()])
            if final: raise Exception('미정의 '+m.group())
            return '0'
        e=re.sub(r'[A-Za-z_]\w*',f,e)
        return int(eval(e))
    def isz(e):   # 폭 결정
        m=re.match(r'^\$([0-9A-Fa-f]+)',e)
        if m: return {2:1,4:2,6:3}[len(m.group(1))]
        n=re.match(r'^[A-Za-z_]\w*',e).group()
        if n.isupper() and n in (syms or {}): return (3 if syms[n]>0xffff else 2 if syms[n]>0xff else 1)
        return 3 if n[0]=='L' and n[1:2]=='_' else 2
    for final in (0,1):
        pc=org;out=bytearray();a=2;x=2
        for l in lines:
            m=re.match(r'^(\w+):',l)
            if m:
                S[m.group(1)]=pc;l=l[m.end():]
            t=l.split(None,1)
            if not t: continue
            op=t[0].upper();ar=t[1].strip() if len(t)>1 else ''
            if op=='.A8':a=1;continue
            if op=='.A16':a=2;continue
            if op=='.X8':x=1;continue
            if op=='.X16':x=2;continue
            if op in('.DB','.DW'):
                for e in ar.split(','):
                    b=ev(e,S,final).to_bytes(4,'little',signed=False)[:1 if op=='.DB' else 2];out+=b;pc+=len(b)
                continue
            if op in ('BRA','BNE','BEQ','BCC','BCS','BMI','BPL','BVS','BVC'):
                v=ev(ar,S,final)-(pc+2)
                if final and not -128<=v<128: raise Exception('분기 초과 '+l)
                b=bytes([ENC[(op,'r')],v&255])
            elif op in('BRL','PER'):
                b=bytes([ENC[(op,'rl')]])+((ev(ar,S,final)-(pc+3))&0xffff).to_bytes(2,'little')
            elif not ar or ar=='A':
                k=(op,'A') if (op,'A') in ENC and (ar=='A' or (op,'i') not in ENC) else (op,'i'); b=bytes([ENC[k]])
            elif op in('MVN','MVP'):
                p,q=[ev(e,S,final) for e in ar.split(',')]; b=bytes([ENC[(op,'bm')],q,p])
            elif ar[0]=='#':
                v=ev(ar[1:],S,final)
                if op in('REP','SEP'): mo='#1';n=1
                elif (op,'#m') in ENC: mo='#m';n=a
                elif (op,'#x') in ENC: mo='#x';n=x
                b=bytes([ENC[(op,mo)]])+(v&(256**n-1)).to_bytes(n,'little')
            else:
                if op in('JSL','JML'): e=ar;mo='al';n=3
                elif op in('JSR','JMP','PEA'): e=ar;mo='a';n=2
                else:
                    r=ar.replace(' ','')
                    if r.startswith('['):
                        e,s=r[1:].split(']');n=1;mo='dily' if s else 'dil'
                    elif r.startswith('('):
                        e,s=r[1:].split(')');n=1
                        if e.endswith(',s'): e=e[:-2];mo='sriy'
                        elif e.endswith(',x'): e=e[:-2];mo='dxi'
                        else: mo='diy' if s else 'di'
                    else:
                        e,_,s=r.partition(',')
                        if s=='s': n=1;mo='sr'
                        else:
                            n=isz(e);mo={1:'d',2:'a',3:'al'}[n]+s
                v=ev(e,S,final);b=bytes([ENC[(op,mo)]])+(v&(256**n-1)).to_bytes(n,'little')
            out+=b;pc+=len(b)
    return bytes(out),S
