"""Trees in the plain view of docs/02: decoder of Z rows, and (where an index has no Z rows) the same lowering from tree-sitter."""
import ctypes as C, re, os
KIND = {1:'file',2:'import',3:'class',4:'field',5:'function',6:'param',7:'var',8:'assign',9:'call',10:'kw',11:'new',12:'object',13:'pair',14:'text',15:'name',16:'member',17:'index',18:'concat',19:'either',20:'list',21:'return',22:'annot',23:'other'}

class N:
    __slots__=('k','name','aux','line','kids','x')
    def __init__(s,k,name='',aux='',line=1,kids=None,x=0):
        s.k=k;s.name=name;s.aux=aux;s.line=line;s.kids=kids if kids is not None else [];s.x=x

def decode(a,b):
    def uv(buf,i):
        n=sh=0
        while True:
            c=buf[i];i+=1;n|=(c&127)<<sh;sh+=7
            if c<128:return n,i
    cnt,i=uv(a,0);names=['']
    for _ in range(cnt):
        n,i=uv(a,i);names.append(a[i:i+n].decode('utf-8','replace'));i+=n
    pos=0;line=0
    def zz(u): return (u>>1)^-(u&1)
    def node(keep=False):
        nonlocal pos,line
        mode=0;x=0;flags=0
        h=b[pos];pos+=1
        if h==0x1f:
            m=b[pos];pos+=1;mode=m&3
            if m&4: x=b[pos];pos+=1
            if m&8: _,pos=uv(b,pos)
            if m&16: flags=b[pos];pos+=1
            if m&32: _,pos=uv(b,pos)
            h=b[pos];pos+=1
        if h==0: return []
        k=h&31;name=aux=''
        if h&32: j,pos=uv(b,pos);name=names[j]
        if h&64: j,pos=uv(b,pos);aux=names[j]
        d,pos=uv(b,pos);line+=zz(d)
        nd=N(KIND.get(k,'other'),name,aux,line,x=x)
        kids=[]
        if h&128:
            c,pos=uv(b,pos)
            for i in range(c):
                zero = b[pos]==0
                r=node(keep or x==47)
                if zero: kids.append(None)
                else: kids.extend(r)
        nd.kids=kids
        if x==47 or (nd.k=='other' and nd.aux=='spread'): nd.k='spread'
        if mode==1 and not keep: return []
        if mode==2: return kids
        return [nd]
    return node()[0]
