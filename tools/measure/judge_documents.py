#!/usr/bin/env python3
"""tools/measure/judge_documents.py FOLDER   Reads each YAML and JSON file of a repository with `grafel document` and with PyYAML, and names every difference."""
import os,subprocess,sys,yaml,json,collections,concurrent.futures as F
C=sys.argv[1]; G=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),'grafel')
fs=[f for f in subprocess.run(['git','-C',C,'ls-files','-z'],capture_output=True,text=True).stdout.split('\0') if f.endswith(('.yaml','.yml','.json'))]
fs=[f for f in fs if os.path.isfile(C+'/'+f) and os.path.getsize(C+'/'+f)<1_000_000]
L=yaml.CSafeLoader if hasattr(yaml,'CSafeLoader') else yaml.SafeLoader
def esc(s): return s.replace('\n','\\n').replace('\t','\\t').replace('\r','\\r')
def show(n,key,d,out):
    if n.id=='scalar': v=esc(n.value)
    base='' if n.id=='scalar' else None
    k=(key+':') if key is not None else '-'
    out.append('  '*d+k+((' '+v) if n.id=='scalar' and v!='' else ''))
    if n.id=='mapping':
        seen=collections.OrderedDict()
        for a,b in n.value:
            ks=a.value if a.id=='scalar' else '?'
            if ks=='<<' and a.id=='scalar': return None
            seen.pop(ks,None); seen[ks]=b
        for a,b in seen.items():
            if show(b,esc(a),d+1,out) is None: return None
    elif n.id=='sequence':
        for b in n.value:
            if show(b,None,d+1,out) is None: return None
    return out
def one(f):
    p=subprocess.run([G,'document',C+'/'+f],capture_output=True)
    t=open(C+'/'+f,'rb').read(); 
    try: docs=[x for x in yaml.compose_all(t,Loader=L)]
    except Exception as e: docs=None
    if p.returncode: return f,('both' if docs is None else 'we refuse'),p.stderr.decode()[-120:]
    if docs is None: return f,'only we read',''
    want=['-']
    for d in docs:
        if d is not None and show(d,None,1,want) is None: return f,'merge',''
    import re
    got=[re.sub(r'  :\d+$','',l) for l in p.stdout.decode('utf-8','replace').rstrip('\n').split('\n')]
    got=[re.sub(r'^( *(?:- |[^\s].*?: |-$)?)(![\w:.\-/]+)( |$)',lambda m:m[1]+('' if m[3] else ''),l).rstrip() if '!' in l else l.rstrip() for l in got]
    want=[l.rstrip() for l in want]
    if got==want: return f,'same',''
    i=next((i for i,(a,b) in enumerate(zip(got,want)) if a!=b),min(len(got),len(want)))
    return f,'differs',f'{got[i:i+1]} != {want[i:i+1]}'
with F.ThreadPoolExecutor(3) as e: R=list(e.map(one,fs))
print(len(fs),collections.Counter(r[1] for r in R))
for w in ('differs','we refuse','only we read'):
    X=[r for r in R if r[1]==w]; print('##',w,len(X))
    for r in X[:14]: print('  ',r[0][-60:],r[2][:230])
