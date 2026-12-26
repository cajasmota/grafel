import struct
def uv(b,i):
    n=s=0
    while True:
        c=b[i];i+=1;n|=(c&127)<<s;s+=7
        if c<128:return n,i
def st(b,i):
    n,i=uv(b,i);return b[i:i+n],i+n
def frames(path):
    with open(path,'rb') as f:
        off=0
        while True:
            h=f.read(4)
            if len(h)<4:return
            n=struct.unpack('<I',h)[0];d=f.read(n)
            yield off,d
            off+=4+n
def rows(d):
    p,i=st(d,0)
    out=[]
    while i<len(d):
        k=chr(d[i]);i+=1
        s,i=uv(d,i);e,i=uv(d,i);l,i=uv(d,i);el,i=uv(d,i)
        a,i=st(d,i);b,i=st(d,i);c,i=st(d,i)
        out.append((k,s,e,l,el,a,b,c))
    return p.decode('utf-8','replace'),out
