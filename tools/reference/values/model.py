"""A file's tree as scopes: functions, classes, names."""
import re, os
import trees

def pattern_names(p):
    """names bound by a destructuring pattern text -> (name, path, default text)"""
    p=p.strip()
    if not p or p[0] not in '{[': return []
    inner=p[1:-1];parts=[];depth=0;cur=''
    for ch in inner:
        if ch in '{[(':depth+=1
        if ch in '}])':depth-=1
        if ch==',' and depth==0: parts.append(cur);cur=''
        else: cur+=ch
    parts.append(cur);out=[]
    for i,q in enumerate(parts):
        q=q.strip()
        if not q: continue
        dflt=None
        m=re.match(r'^([^={\[]+?)\s*=\s*(.+)$',q,re.S)
        if m: q,dflt=m.group(1).strip(),m.group(2).strip()
        if p[0]=='[': out.append((q.split(':')[0].strip().lstrip('.'),(str(i),),dflt));continue
        if q.startswith('...'): out.append((q[3:].strip(),(),dflt));continue
        if ':' in q:
            k,v=q.split(':',1);v=v.strip();k=k.strip().strip('\'"')
            if v.startswith(('{','[')): out+=[(n,(k,)+pa,d) for n,pa,d in pattern_names(v)]
            else: out.append((v.split('=')[0].strip(),(k,),dflt))
        else: out.append((q,(q,),dflt))
    return out

class Fn:
    def __init__(s,fm,idx,node,parent,name,cls):
        s.fm=fm;s.key=(fm.fid,idx);s.node=node;s.parent=parent;s.name=name;s.cls=cls
        s.params=[];s.locals={};s.calls=[];s.returns=[];s.gid=None;s.writes={}
        s.line=node.line if node else 0
    def ancestors(s):
        f=s
        while f:
            yield f;f=f.parent
class Cls:
    def __init__(s,fm,name,node):
        s.key=(fm.fid,name);s.fm=fm;s.name=name;s.fields={};s.types={};s.methods={};s.ctor=None;s.annot={}

class FileModel:
    def __init__(s,ix,fid):
        s.fid=fid;s.path,s.lang,s.filenode=ix.files[fid]
        s.fns=[];s.classes={};s.imports={};s.exports={}
        for a,b,c in ix.imports.get(fid,[]):
            if s.lang=='java': s.imports[a.split('.')[-1]]=(a,'*')
            elif s.lang=='go': s.imports[a or re.sub(r'/v\d+$','',b).split('/')[-1]]=(b,'*')
            else: s.imports[a]=(b,c or '*')
        for a,b,c in ix.exports.get(fid,[]):
            s.exports[a]=(b,c)
        tree=ix.tree(fid)
        s.top=s.newfn(None,None,'',None);s.top.gid=s.filenode
        for c in tree.kids: s.walk(c,s.top,None,None)
        if s.lang=='java' or s.lang=='go': pass
        graph=ix.funcs(fid)
        byname={}
        for gid,name,line,ln in graph: byname.setdefault(name,[]).append((line,gid,ln))
        used=set()
        for f in s.fns[1:]:
            names=[f.name]
            if f.cls: names.append(f.cls.name+'.'+f.name)
            if s.lang=='go' and f.node.aux: names.append(f.node.aux+'.'+f.name)
            best=None
            for n in names:
                for line,gid,ln in byname.get(n,[]):
                    d=abs(line-f.line)
                    if gid not in used and d<=4 and (best is None or d<best[0]): best=(d,gid)
            if best: f.gid=best[1];used.add(best[1])
        for f in s.fns[1:]:
            if f.gid is None:
                p=f.parent
                while p.gid is None: p=p.parent
                f.gid=p.gid;f.borrowed=True
        s.bygid={}
        for f in s.fns:
            s.bygid.setdefault(f.gid,[]).append(f)
    def newfn(s,node,parent,name,cls):
        f=Fn(s,len(s.fns),node,parent,name,cls);s.fns.append(f);f.borrowed=False;return f
    def func(s,node,parent,name,cls):
        f=s.newfn(node,parent,name or node.name,cls)
        node.x=-len(s.fns)   # index of its Fn, negated
        i=0
        for c in node.kids:
            if c is None: continue
            if c.k=='param':
                if s.lang=='python' and i==0 and c.name in ('self','cls') and cls: continue
                if s.lang=='go' and node.aux and i==0 and not f.params and c.aux==node.aux: f.recv=c.name;continue
                dflt=None;stored=False
                for q in c.kids:
                    if q.k=='other' and q.aux=='stored': stored=True
                    elif q.k!='annot': dflt=q
                f.params.append((c.name,dflt,c.aux,[q for q in c.kids if q.k=='annot']))
                if cls and stored: 
                    cls.fields.setdefault(c.name,[]).append((('param',i),f));cls.types[c.name]=c.aux
                if cls and s.lang in ('java','typescript') and name=='' : pass
                i+=1
            elif c.k=='annot': pass
            else: s.walk(c,f,None,None)
        return f
    def klass(s,node,scope,name):
        cl=Cls(s,name or node.name,node);s.classes[cl.name]=cl
        for c in node.kids:
            if c is None: continue
            if c.k=='annot':
                cl.annot[c.name]=c
            elif c.k=='field':
                v=[q for q in c.kids if q.k!='annot'];an=[q for q in c.kids if q.k=='annot']
                cl.types[c.name]=c.aux
                if an: cl.annot['.'+c.name]=an
                if v:
                    if v[0].k=='function':
                        cl.methods[c.name]=s.func(v[0],scope,c.name,cl)
                    else:
                        cl.fields.setdefault(c.name,[]).append((v[0],scope));s.walk(v[0],scope,None,cl)
                elif s.lang=='python': pass
            elif c.k=='function':
                f=s.func(c,scope,c.name,cl);cl.methods.setdefault(c.name,f)
                if c.name in ('constructor','__init__',cl.name): cl.ctor=f
            else: s.walk(c,scope,None,cl)
        return cl
    def walk(s,n,f,holder,cls):
        if n is None: return
        k=n.k
        if k=='function':
            fn=s.func(n,f,holder or n.name,cls)
            if n.name or holder: f.locals.setdefault(holder or n.name,[]).append((n,(),f))
            return
        if k=='class': s.klass(n,f,holder);return
        if k=='object':
            for c in n.kids:
                if c is None: continue
                if c.k=='function': s.func(c,f,c.name,cls)
                else: s.walk(c,f,None,cls)
            return
        if k=='var':
            v=n.kids[0] if n.kids else None
            if n.name[:1] in '{[' :
                for nm,path,d in pattern_names(n.name):
                    f.locals.setdefault(nm,[]).append((v,path,f))
            elif s.lang=='go' and f.parent is None and not v:
                f.locals.setdefault(n.name,[]).append((v,(),f))
            else:
                f.locals.setdefault(n.name,[]).append((v,(),f))
            if n.aux: f.writes.setdefault(('type',n.name),n.aux)
            if v:
                if v.k=='function': s.func(v,f,n.name,cls);return
                if v.k=='class': s.klass(v,f,n.name);return
                if v.k=='call' and f.parent is None:
                    fs=[c for c in v.kids[1:] if c is not None and c.k=='function']
                    if fs and not fs[0].name: fs[0].name=n.name
                s.walk(v,f,n.name,cls)
            return
        if k=='pair':
            v=n.kids[0] if n.kids else None
            if v is not None and v.k=='function': s.func(v,f,n.name,cls);return
        if k=='assign' and len(n.kids)==2:
            l,r=n.kids
            if l is not None and l.k=='name':
                for a in f.ancestors():
                    if l.name in a.locals or any(p[0]==l.name for p in a.params):
                        a.locals.setdefault(l.name,[]).append((r,(),f));break
                else: f.locals.setdefault(l.name,[]).append((r,(),f))
                if s.lang=='python': pass
            elif l is not None and l.k=='member' and l.kids and l.kids[0] is not None and l.kids[0].k=='name':
                obj=l.kids[0].name
                if obj in ('this','self') and f.cls:
                    f.cls.fields.setdefault(l.name,[]).append((r,f))
                elif obj=='module' or obj=='exports': pass
                else:
                    for a in f.ancestors():
                        if obj in a.locals:
                            a.writes.setdefault(('set',obj),[]).append((l.name,r,f));break
            if r is not None and r.k=='function':
                s.func(r,f,l.name if l is not None else '',cls);return
            s.walk(l,f,None,cls);s.walk(r,f,None,cls);return
        if k=='return':
            if n.kids: f.returns.append(n.kids[0])
        if k in ('call','new'):
            f.calls.append(n)
        for c in n.kids: s.walk(c,f,holder if k in ('either','other','object') else None,cls)
