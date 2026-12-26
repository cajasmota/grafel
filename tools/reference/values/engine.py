import re, collections, json
import model, tables

UNDEF=('undef',)
def U(r): return ('u',r)
def S(t): return ('s',t)
MAXALT=8; MAXDEPTH=6

def alt(vs):
    out=[]
    for v in vs:
        for w in (v[1] if v[0]=='alt' else [v]):
            if w not in out: out.append(w)
    if not out: return UNDEF
    if len(out)==1: return out[0]
    if len(out)>MAXALT: return U('too many')
    return ('alt',tuple(out))
def cat(vs):
    out=[]
    for v in vs:
        for w in (v[1] if v[0]=='cat' else [v]):
            if w[0]=='s' and out and out[-1][0]=='s': out[-1]=S(out[-1][1]+w[1])
            else: out.append(w)
    if len(out)==1: return out[0]
    if not out: return S('')
    if len(out)>40: return U('too long')
    return ('cat',tuple(out))
def co(a,b):
    if a==UNDEF: return b
    if a[0]=='s': return a if a[1] else b
    if a==b: return a
    if a[0]=='ch': return ('ch',a[1],co(a[2],b),co(a[3],b))
    if a[0] in ('p','this','co'): return ('co',a,b)
    if a[0]=='alt': return alt([co(x,b) for x in a[1]])
    if a[0]=='u': return alt([a,b]) if b[0]=='s' else a
    return alt([a,b])

def member(v,n,d=0):
    t=v[0]
    if d>6: return U('deep')
    if t in ('p','this'):
        if len(v[-1])>4: return U('deep')
        return v[:-1]+(v[-1]+(n,),)
    if t=='o':
        for e in reversed(v[1]):
            if e[0]=='k' and e[1]==n: return e[2]
            if e[0]=='sp':
                r=member(e[1],n,d+1)
                if r!=UNDEF:
                    if r[0]=='ch' and UNDEF in (r[2],r[3]):
                        earlier=member(('o',v[1][:v[1].index(e)]),n,d+1)
                        return ('ch',r[1],earlier if r[2]==UNDEF else r[2],earlier if r[3]==UNDEF else r[3])
                    if r[0] in ('p','this'):
                        earlier=member(('o',v[1][:v[1].index(e)]),n,d+1)
                        return co(r,earlier) if earlier!=UNDEF else r
                    return r
        return UNDEF
    if t=='alt': return alt([member(x,n,d+1) for x in v[1]])
    if t=='co': return co(member(v[1],n,d+1),member(v[2],n,d+1))
    if t=='ch':
        x=member(v[2],n,d+1);y=member(v[3],n,d+1)
        return x if x==y else ('ch',v[1],x,y)
    if t=='lib': return ('lib',v[1],v[2]+(n,))
    if t=='set': return ('set',v[1]+'.'+n)
    if t=='undef': return UNDEF
    if t=='u': return v
    return U('member of '+t)

def pre(base):
    """a start of the address that may be absent: base and a slash, or nothing"""
    return S('') if base==UNDEF else ('pre',base)

def places(v,out=None):
    if out is None: out=[]
    t=v[0]
    if t in ('p','this'): out.append(v)
    elif t=='cat' or t=='alt':
        for x in v[1]: places(x,out)
    elif t=='co': places(v[1],out);places(v[2],out)
    elif t=='pre': places(v[1],out)
    elif t=='ch': places(v[2],out);places(v[3],out)
    elif t=='o':
        for e in v[1]: places(e[-1],out)
    return out

def subst(v,fm):
    t=v[0]
    if t in ('p','this'):
        r=fm(v); return v if r is None else r
    if t=='cat': return cat([subst(x,fm) for x in v[1]])
    if t=='alt': return alt([subst(x,fm) for x in v[1]])
    if t=='co': return co(subst(v[1],fm),subst(v[2],fm))
    if t=='pre': return pre(subst(v[1],fm))
    if t=='ch': return ('ch',v[1],subst(v[2],fm),subst(v[3],fm))
    if t=='o': return ('o',tuple((e[0],e[1],subst(e[2],fm)) if e[0]=='k' else ('sp',subst(e[1],fm)) for e in v[1]))
    if t=='inst': return ('inst',v[1],subst(v[2],fm))
    return v

def splits(v):
    """alternatives of an argument, so that what belongs together stays together"""
    if v[0]=='alt': return list(v[1])
    if v[0]=='o':
        for i,e in enumerate(v[1]):
            if e[0]=='sp' and e[1][0]=='alt': return [('o',v[1][:i]+(('sp',x),)+v[1][i+1:]) for x in e[1][1]]
    return [v]

# ---- rendering
def expandc(v):
    """[(tokens, {condition: branch})]"""
    t=v[0]
    if t=='s': return [([('t',v[1])],{})]
    if t=='set': return [([('set',v[1])],{})]
    def join(x,y):
        out=[]
        for a,c in x:
            for b,d in y:
                if all(c.get(k,d[k])==d[k] for k in d): out.append((a+b,{**c,**d}))
        return out[:MAXALT*2]
    if t=='cat':
        out=[([],{})]
        for x in v[1]: out=join(out,expandc(x))
        return out
    if t=='alt': return [y for x in v[1] for y in expandc(x)][:MAXALT*2]
    if t=='ch':
        out=[]
        for br,x in ((0,v[2]),(1,v[3])):
            out+=[(a,{**c,v[1]:br}) for a,c in expandc(x) if c.get(v[1],br)==br]
        return out
    if t=='pre': return join(expandc(v[1]),[([('t','/')],{})])
    if t=='co':
        r=expandc(v[2])
        return r if [a for a,_ in r]!=[[('?',)]] else [([('?',)],{})]
    return [([('?',)],{})]
def expand(v): return [a for a,_ in expandc(v)]

def path_of(tokens):
    i=0;tail=False
    while i<len(tokens) and (tokens[i][0]!='t' or tokens[i][1]==''):
        if tokens[i][0]!='t': tail=True
        i+=1
    s=''.join(x[1] if x[0]=='t' else '\x01' for x in tokens[i:])
    m=re.match(r'^[a-zA-Z][\w+.-]*://[^/?#]*',s)
    if m: s=s[m.end():];tail=False
    elif s.startswith('\x01://'): s=s[4:];j=s.find('/');s=s[j:] if j>=0 else ''
    s=re.split(r'[?#]',s)[0]
    s=s.replace('\x01','{}')
    s=re.sub(r'/{2,}','/','/'+s)
    s=re.sub(r'(?<=[\w.=-])(\{\})+$','',s)       # a glued suffix: the query
    s=re.sub(r'(\{\})+','{}',s).rstrip('/')
    return s or '/', tail

def has_literal(v):
    """a literal part of the address besides slashes, in every alternative"""
    return all(re.search(r'[A-Za-z0-9]',path_of(t)[0].replace('{}','')) for t in expand(v)) and not places_leading_only(v)
def places_leading_only(v): return False

def is_test(p):
    return p.endswith('_test.go') or '.test.' in p or '.spec.' in p or '/test/' in p or '/tests/' in p or '/__tests__/' in p or p.startswith(('test/','tests/','e2e/')) or '/e2e/' in p or '/src/test/' in p or '/itutil/' in p and False

class Row:
    __slots__=('gives','verb','addr','depth','origin','lib','direct')
    def __init__(s,gives,verb,addr,depth,origin,lib):
        s.gives=gives;s.verb=verb;s.addr=addr;s.depth=depth;s.origin=origin;s.lib=lib
    def key(s): return (s.gives,s.verb,s.addr)

class Engine:
    def __init__(s,ix,awstable=None):
        s.ix=ix;s.models=collections.OrderedDict()
        s.summary=collections.defaultdict(dict)   # fnkey -> {key: Row}
        s.queue=collections.deque();s.queued=set()
        s.facts={}                                # (file,fnname,line,gives,verb,path) -> info
        s.lost=collections.Counter();s.lostseen=set()
        s.applied=set();s.fnseen=set();s.stat=collections.Counter()
        s.aws,s.awsops=tables.aws(awstable) if awstable else (None,{})
        s.busy=set();s.direct=set();s.sitecache={};s.gofields={}
    def fm(s,fid):
        m=s.models.get(fid)
        if m is None:
            m=model.FileModel(s.ix,fid);s.models[fid]=m
        return m
    def fn(s,key): return s.fm(key[0]).fns[key[1]]
    def imports_match(s,m,text):
        return any(text in mod or text in imp for mod,imp in m.imports.values())
    def is_aws_file(s,m):
        return s.aws is not None and any(any(g in mod for g in s.aws['gates']) for mod,imp in m.imports.values())

    # ---------------- values
    def ev(s,n,f,d=0):
        if n is None: return UNDEF
        if d>30: return U('deep')
        k=n.k
        if k=='text': return S(n.name)
        if k=='concat': return cat([s.ev(c,f,d+1) for c in n.kids])
        if k=='name': return s.lookup(n.name,f,d+1)
        if k=='member':
            o=n.kids[0] if n.kids else None
            txt=s.dotted(n)
            if txt:
                m=re.match(r'^(?:process\.env|import\.meta\.env|os\.environ)\.(\w+)$',txt)
                if m: return ('set',m.group(1))
                if txt in ('this.'+n.name,'self.'+n.name) and f.cls:
                    return s.field(f.cls,n.name,f,d+1)
            v=s.ev(o,f,d+1)
            if v[0]=='gorecv': return s.go_field(v[1],n.name,d+1)
            if v[0]=='mod': return s.export(v[1],n.name,d+1)
            if v[0]=='cls':
                cl=s.cls(v[1])
                if cl:
                    if n.name in cl.fields: return alt([s.ev(e,sc,d+1) for e,sc in cl.fields[n.name] if not isinstance(e,tuple)])
                    if n.name in cl.methods: return ('fn',cl.methods[n.name].key)
                return U('member of a class')
            if v[0]=='inst' and v[1][0]=='cls':
                cl=s.cls(v[1][1])
                if cl:
                    if n.name in cl.methods: return ('bound',cl.methods[n.name].key,v)
                    return s.instfield(cl,v,n.name,d+1)
            if v[0]=='inst': return ('meth',v,n.name)
            if v[0]=='ext':
                if v[1]=='net/http' and n.name.startswith('Method'): return S(n.name[6:].upper())
                if n.name in ('GET','POST','PUT','PATCH','DELETE','HEAD','OPTIONS'): return S(n.name)   # a constant of a file that was not read
                if re.match(r'^[A-Z][A-Z0-9_]+$',n.name): return ('set',n.name)
                return ('ext',v[1]+'.'+n.name)
            if v[0]=='lib' and v[1]=='gohttp' and n.name.startswith('Method'): return S(n.name[6:].upper())
            return member(v,n.name)
        if k=='object':
            out=[]
            for c in n.kids:
                if c is None: continue
                if c.k=='pair':
                    if c.aux=='computed': continue
                    v=c.kids[0] if c.kids else None
                    if f.fm.lang=='go' and v is not None and len(c.kids)>1: v=c.kids[0]
                    out.append(('k',c.name,s.ev(v,f,d+1)))
                elif c.k=='spread': out.append(('sp',s.ev(c.kids[0],f,d+1) if c.kids else U('spread')))
                elif c.k=='function' and c.x<0: out.append(('k',c.name,('fn',(f.fm.fid,-c.x-1))))
                elif c.k=='kw': out.append(('k',c.name,s.ev(c.kids[0],f,d+1) if c.kids else UNDEF))
            return ('o',tuple(out))
        if k=='either':
            if len(n.kids)<2: return s.ev(n.kids[0],f,d+1) if n.kids else UNDEF
            a=s.ev(n.kids[0],f,d+1);b=s.ev(n.kids[1],f,d+1)
            if n.name and a!=UNDEF and b!=UNDEF: return ('ch',(f.key[0],n.name),a,b)
            return alt([a,b]) if a[0]=='s' and b[0]=='s' and a[1] and b[1] else co(a,b)
        if k=='function':
            return ('fn',(f.fm.fid,-n.x-1)) if n.x<0 else U('function')
        if k in ('call','new'): return s.evcall(n,f,d+1)
        if k=='assign' and len(n.kids)==2: return s.ev(n.kids[1],f,d+1)
        if k=='index' and len(n.kids)==2:
            o=s.ev(n.kids[0],f,d+1);i=n.kids[1]
            if s.dotted(n.kids[0]) in ('process.env','os.environ') and i.k=='text': return ('set',i.name)
            if i is not None and i.k=='text': return member(o,i.name)
            # R1: a key nobody knows into a constant object: one of its values
            if o[0]=='o' and 0<len(o[1])<=MAXALT and all(e[0]=='k' and e[2][0]=='s' for e in o[1]): return alt([e[2] for e in o[1]])
            return U('index')
        if k=='other':
            ks=[c for c in n.kids if c is not None]
            if len(ks)==1: return s.ev(ks[0],f,d+1)
            return U('expression')
        return U(k)
    def dotted(s,n):
        if n is None: return None
        if n.k=='name': return n.name
        if n.k=='member' and n.kids:
            a=s.dotted(n.kids[0]);return a and a+'.'+n.name
        if n.k=='other' and n.name=='' and len(n.kids)==1: return s.dotted(n.kids[0])
        return None
    def cls(s,key):
        return s.fm(key[0]).classes.get(key[1])
    def lookup(s,name,f,d=0):
        if name in ('this','self') and f.cls:
            return ('self',f.cls.key)
        if name in ('undefined','null','nil','None'): return UNDEF
        if f.fm.lang=='go':
            for a in f.ancestors():
                if getattr(a,'recv',None)==name: return ('gorecv',(a.fm.path.rsplit('/',1)[0],a.node.aux))
        key=(f.key,name)
        if key in s.busy or d>30: return U('circle')
        s.busy.add(key)
        try:
            a=f
            while a:
                if a.node is not None:
                    for i,(pn,dflt,ty,_) in enumerate(a.params):
                        if pn==name:
                            v=('p',a.key,i,())
                            if name in a.locals: 
                                return alt([v]+[s.ev(e,sc,d+1) for e,_,sc in a.locals[name] if e is not None and not s.uses(e,name)])
                            return v
                        if pn[:1] in '{[':
                            for nm,path,df in model.pattern_names(pn):
                                if nm==name:
                                    v=('p',a.key,i,path)
                                    if df and df[:1] in '\'"`': v=co(v,S(df[1:-1]))
                                    return v
                if name in a.locals:
                    vals=[]
                    for e,path,sc in a.locals[name]:
                        if e is None: continue
                        if e.k=='function' and e.x<0: v=('fn',(a.fm.fid,-e.x-1))
                        elif e.k=='class': v=('cls',(a.fm.fid,name))
                        else: v=s.ev(e,sc,d+1)
                        for p in path:
                            if p in (name,) or p: v=member(v,p)
                        vals.append(v)
                    if not vals:
                        t=a.writes.get(('type',name))
                        if t: return s.typed(t,a.fm) or U('declared')
                        return U('declared')
                    v=alt(vals)
                    for field,e,sc in a.writes.get(('set',name),[]):
                        if v[0]=='o': v=('o',v[1]+(('k',field,s.ev(e,sc,d+1)),))
                    t=a.writes.get(('type',name))
                    if t and v[0]=='u': return s.typed(t,a.fm) or v
                    return v
                a=a.parent
            m=f.fm
            if name in m.classes: return ('cls',(m.fid,name))
            if name in m.imports: return s.imported(m,*m.imports[name],d+1)
            if f.cls and (name in f.cls.fields or name in f.cls.types): return s.field(f.cls,name,f,d+1)
            if m.lang=='go':
                v=s.gopkg(m,name,d)
                if v: return v
            if name in ('fetch','window','globalThis') and m.lang=='typescript':
                return ('lib','fetch',()) if name=='fetch' else ('ext','window')
            return U('global')
        finally: s.busy.discard(key)
    def uses(s,e,name):
        if e.k=='name': return e.name==name
        return any(c is not None and s.uses(c,name) for c in e.kids)
    def gopkg(s,m,name,d):
        """a name of another file of the same folder"""
        folder=m.path.rsplit('/',1)[0]
        if not hasattr(s,'_folders'):
            s._folders=collections.defaultdict(list)
            for fid,(p,l,_) in s.ix.files.items():
                if l=='go': s._folders[p.rsplit('/',1)[0]].append(fid)
        for fid in s._folders[folder]:
            if fid==m.fid: continue
            if not s.ix.db.execute('select 1 from node where file=? and name=? limit 1',(fid,name)).fetchone(): continue
            o=s.fm(fid)
            if name in o.top.locals: return s.lookup(name,o.top,d+1)
        return None
    def imported(s,m,mod,imp,d=0):
        for k,v in tables.HTTP_MODULES.items():
            if mod==k:
                p=() if imp in ('*','default') else (imp,)
                return ('lib',v,p)
        if m.lang=='java':
            cls=mod.split('.')[-1]
            c=s.ix.suffixes().get(('java',mod.replace('.','/')),[])
            if c: return ('cls',(c[0],cls))
            return ('ext',mod)
        fid=s.ix.resolve(m.fid,mod)
        if fid is None and m.lang=='python' and imp not in ('*',):
            fid=s.ix.resolve(m.fid,mod+'.'+imp)
            if fid: return ('mod',fid)
        if fid is None: return ('ext',mod if imp in ('*','default') else mod+'.'+imp)
        if imp=='*' or (m.lang=='python' and imp==mod): return ('mod',fid)
        return s.export(fid,imp,d+1)
    def export(s,fid,name,d=0):
        if d>30: return U('deep')
        o=s.fm(fid)
        local=name
        if name in o.exports:
            b,c=o.exports[name]
            if b:
                t=s.ix.resolve(fid,b)
                return s.export(t,c or name,d+1) if t else ('ext',b)
            local=c or name
        if local in o.top.locals or local in o.imports or local in o.classes: return s.lookup(local,o.top,d+1)
        for a,(b,c) in o.exports.items():
            if a=='*':
                t=s.ix.resolve(fid,b)
                if t:
                    r=s.export(t,name,d+1)
                    if r[0]!='u': return r
        if o.lang=='python':
            t=s.ix.resolve(fid,'.'+name)
            if t: return ('mod',t)
        return U('export not found')
    def folder_files(s,folder):
        if not hasattr(s,'_folders'):
            s._folders=collections.defaultdict(list)
            for fid,(p,l,_) in s.ix.files.items():
                if l=='go': s._folders[p.rsplit('/',1)[0]].append(fid)
        return s._folders[folder]
    def go_field(s,recv,name,d):
        """a field of a Go struct: what the literals of the type give it, constructor parameters followed to the callers"""
        key=(recv,name)
        if key in s.gofields: return s.gofields[key]
        s.gofields[key]=U('field, in a circle')
        folder,typ=recv;vals=[]
        for fid in s.folder_files(folder):
            if is_test(s.ix.files[fid][0]) or typ not in s.ix.callnames.get(fid,()): continue
            m=s.fm(fid)
            def walk(x,fn):
                if x.k=='function' and x.x<0: fn=m.fns[-x.x-1]
                if x.k=='object' and x.name.split('.')[-1]==typ:
                    for c in x.kids:
                        if c is not None and c.k=='pair' and c.name==name and c.kids:
                            vals.extend(s.open_up(s.ev(c.kids[0],fn,d+1),fn,d,0))
                for c in x.kids:
                    if c is not None: walk(c,fn)
            walk(s.ix.tree(fid),m.top)
        r=alt(vals) if vals else U('a field nobody sets')
        s.gofields[key]=r
        return r
    def open_up(s,v,fn,d,depth):
        """replace the parameters of fn by what its callers pass"""
        if not places(v) or depth>=3: return [v]
        out=[]
        for F,n,inst in s.sites(fn)[:8]:
            if is_test(F.fm.path): continue
            pos,kw=s.args(n,F)
            out+=s.open_up(subst(v,s.binder(fn,pos,kw,F,inst)),F,d,depth+1)
        return out[:8] or [v]
    def typed(s,t,m):
        e=tables.TYPED.get(t)
        if e and s.imports_match(m,e[1]): return ('inst',(e[0],),('o',()))
        if t=='Client' and m.lang=='go' and s.imports_match(m,'net/http'): return ('inst',('gohttpclient',),('o',()))
        return None
    def field(s,cl,name,f,d):
        ty=cl.types.get(name)
        if ty:
            r=s.typed(ty,cl.fm)
            if r: return r
        ann=cl.annot.get('.'+name)
        if ann:
            for a in ann:
                if a.name=='Value' and a.kids and a.kids[0].kids:
                    t=a.kids[0].kids[0].name
                    return ('set',re.sub(r'^\$\{([^:}]*).*$',r'\1',t))
        if name in cl.fields:
            vals=[]
            for e,sc in cl.fields[name]:
                if isinstance(e,tuple): vals.append(('this',cl.key,(name,)))
                elif sc.node is not None and sc is cl.ctor and s.has_param(e,sc):
                    v=s.ev(e,sc,d+1)
                    vals.append(v if v[0]=='inst' else ('this',cl.key,(name,)))
                else:
                    v=s.ev(e,sc,d+1)
                    vals.append(('this',cl.key,(name,)) if places(v) and v[0]!='inst' else v)
            return alt(vals)
        if name in cl.methods: return ('bound',cl.methods[name].key,('self',cl.key))
        if cl.ctor:
            for i,(pn,*_) in enumerate(cl.ctor.params):
                if pn==name: return ('this',cl.key,(name,))
        if cl.fm.lang=='java' and ty:
            if ty in cl.fm.imports: 
                v=s.imported(cl.fm,*cl.fm.imports[ty],d+1)
                return ('obj_of',v[1]) if v[0]=='cls' else v
        return U('field')
    def has_param(s,e,sc):
        return any(s.uses(e,p[0]) for p in sc.params)
    def instfield(s,cl,inst,name,d=0):
        """the value of a field of one instance: the constructor's expression with the arguments of this instance"""
        args=dict((e[1],e[2]) for e in inst[2][1] if e[0]=='k')
        def one():
            if name not in cl.fields:
                return args.get(name,U('field')) if cl.ctor else U('field')
            vals=[]
            for e,sc in cl.fields[name]:
                if isinstance(e,tuple):
                    i=e[1];vals.append(args.get(str(i),s.default(sc,i)))
                else:
                    v=s.ev(e,sc,d+1)
                    def fm(p,sc=sc):
                        if p[0]=='p' and p[1]==sc.key:
                            x=args.get(str(p[2]),s.default(sc,p[2]))
                            for q in p[3]: x=member(x,q)
                            return x
                        if p[0]=='this' and p[1]==cl.key and p[2][0]!=name: 
                            x=s.instfield(cl,inst,p[2][0],d+1)
                            for q in p[2][1:]: x=member(x,q)
                            return x
                    vals.append(subst(v,fm))
            return alt(vals)
        if d>8: return U('deep')
        return one()
    def default(s,f,i):
        if i<len(f.params) and f.params[i][1] is not None: return s.ev(f.params[i][1],f.parent or f)
        return UNDEF

    def args(s,n,f,d=0):
        ks=n.kids if n.k=='new' else n.kids[1:]
        pos=[];kw=[]
        for c in ks:
            if c is not None and c.k=='kw': kw.append(('k',c.name,s.ev(c.kids[0],f,d+1) if c.kids else UNDEF))
            elif c is not None and c.k=='spread': pos.append(U('spread argument'))
            else: pos.append(s.ev(c,f,d+1))
        return pos,kw

    def evcall(s,n,f,d=0):
        if d>26: return U('deep')
        name=n.name;lang=f.fm.lang
        if n.k=='new':
            if name in tables.NEW and s.imports_match(f.fm,name): return ('inst',(tables.NEW[name],),('o',()))
            v=s.lookup(name,f,d+1)
            if v[0]=='cls':
                cl=s.cls(v[1])
                if cl:
                    pos,kw=s.args(n,f,d)
                    return ('inst',('cls',v[1]),('o',tuple(('k',str(i),x) for i,x in enumerate(pos))+tuple(kw)))
            if name=='URL':
                pos,_=s.args(n,f,d)
                if pos: return cat([pos[1],S('/'),pos[0]]) if len(pos)>1 else pos[0]
            if re.search(r'(Request|Command|Input|Entry)$',name):
                pos,kw=s.args(n,f,d)
                if pos and pos[0][0] in ('o','p'): return pos[0]
                return ('o',tuple(('k',str(i),x) for i,x in enumerate(pos))+tuple(kw))
            return U('new')
        recv=n.kids[0] if n.kids else None
        if recv is not None and name in ('build','Build'):
            keys=[];c=n
            while c is not None and c.k=='call' and c.kids and c.kids[0] is not None:
                c=c.kids[0]
                if c.k=='call' and c.name not in ('builder','toBuilder','newBuilder'):
                    keys.append((c.name,c))
                elif c.k=='call': break
            if c is not None and c.k=='call' and c.name in ('builder','newBuilder','toBuilder'):
                root=s.dotted(c.kids[0]) or ''
                out=[]
                for k,cn in reversed(keys):
                    pos,_=s.args(cn,f,d)
                    out.append(('k',k,pos[0] if pos else UNDEF))
                if root.endswith('WebClient'):
                    base=next((e[2] for e in out if e[1]=='baseUrl'),UNDEF)
                    return ('inst',('webclient',),('o',(('k','baseURL',base),)))
                return ('o',tuple(out))
        if name in tables.ENV_CALLS:
            pos,_=s.args(n,f,d)
            if pos and pos[0][0]=='s': return ('set',pos[0][1])
        if name in tables.ENCODE: return U('encoded')
        if lang=='python' and name=='get' and s.dotted(recv)=='os.environ':
            pos,_=s.args(n,f,d)
            if pos and pos[0][0]=='s': return ('set',pos[0][1])
        if name in ('Sprintf','format','formatted','Format'):
            pos,kw=s.args(n,f,d)
            fmt=None
            if pos and pos[0][0]=='s' and (name=='Sprintf' or '%' in pos[0][1]): fmt,rest=pos[0][1],pos[1:]
            elif recv is not None:
                v=s.ev(recv,f,d+1)
                if v[0]=='s': fmt,rest=v[1],pos
            if fmt is not None:
                parts=re.split(r'(%[-+ #0-9.]*[a-zA-Z]|\{[^}]*\})',fmt);out=[];i=0
                for j,p in enumerate(parts):
                    if j%2: out.append(rest[i] if i<len(rest) else U('format'));i+=1
                    else: out.append(S(p))
                return cat(out)
        if recv is not None and name in ('concat','JoinPath'):
            pos,_=s.args(n,f,d);return cat([s.ev(recv,f,d+1)]+pos)
        if name in tables.STRING_ARG and recv is None or (name in tables.STRING_ARG and s.dotted(recv) in ('String','aws','Objects','Path','Paths')):
            pos,_=s.args(n,f,d)
            if pos: return pos[0]
        if recv is not None and name in tables.STRING_KEEP:
            return s.ev(recv,f,d+1)
        callee=s.callee(n,f,d)
        if callee[0]=='lib':
            root,p=callee[1],callee[2]
            if root=='axios' and p==('create',):
                pos,_=s.args(n,f,d);return ('inst',('axios',),pos[0] if pos else ('o',()))
            if root=='requests' and p in (('Session',),('Client',),('AsyncClient',)):
                pos,kw=s.args(n,f,d);return ('inst',('requests',),('o',tuple(kw)))
            return U('library result')
        if callee[0]=='meth' and callee[1][1][0]=='axios' and callee[2]=='create':
            pos,_=s.args(n,f,d);return ('inst',('axios',),('o',(('sp',callee[1][2]),('sp',pos[0] if pos else UNDEF))))
        if callee[0]=='ext' and callee[1].endswith('WebClient.create'):
            pos,_=s.args(n,f,d);return ('inst',('webclient',),('o',(('k','baseURL',pos[0] if pos else UNDEF),)))
        if name=='create' and s.dotted(recv)=='WebClient' and s.imports_match(f.fm,'WebClient'):
            pos,_=s.args(n,f,d);return ('inst',('webclient',),('o',(('k','baseURL',pos[0] if pos else UNDEF),)))
        if callee[0] in ('fn','bound'):
            g=s.fn(callee[1])
            key=('ret',g.key)
            if key in s.busy or d>20 or not g.returns: return U('result of a call')
            s.busy.add(key)
            try: rs=[s.ev(r,g,d+2) for r in g.returns[:6]]
            finally: s.busy.discard(key)
            v=alt(rs)
            pos,kw=s.args(n,f,d)
            return subst(v,s.binder(g,pos,kw,f,callee[2] if callee[0]=='bound' else None))
        return U('result of a call')

    def callee(s,n,f,d=0):
        name=n.name;recv=n.kids[0] if n.kids else None
        if recv is None:
            if not name: return U('computed')
            if f.cls and f.fm.lang=='java' and name in f.cls.methods: return ('bound',f.cls.methods[name].key,('self',f.cls.key))
            return s.lookup(name,f,d+1)
        if not name: return s.ev(recv,f,d+1)
        fake=model.trees.N('member',name,'',n.line,[recv])
        return s.ev(fake,f,d+1)

    def binder(s,g,pos,kw,f,inst):
        gk=g.key
        def fm(p):
            if p[0]=='p':
                if p[1]==gk:
                    i=p[2];v=None
                    if i<len(g.params):
                        pn=g.params[i][0]
                        for e in kw:
                            if e[1]==pn: v=e[2]
                    if v is None: v=pos[i] if i<len(pos) else UNDEF
                    if v==UNDEF: v=s.default(g,i)
                    elif v[0]=='p' and g.params[i:i+1] and g.params[i][1] is not None: v=co(v,s.default(g,i))
                    for q in p[3]: v=member(v,q)
                    return v
                if g.cls is not None and g.cls.ctor is not None and p[1]==g.cls.ctor.key and g is not g.cls.ctor:
                    args=dict((e[1],e[2]) for e in inst[2][1] if e[0]=='k') if inst and inst[0]=='inst' else {}
                    if not args and f.cls is g.cls: return None
                    v=args.get(str(p[2]),s.default(g.cls.ctor,p[2]))
                    for q in p[3]: v=member(v,q)
                    return v
                if any(a.key==p[1] for a in f.ancestors()): return None
                if any(a.key==p[1] for a in g.ancestors()): return U('variable of the maker function')
                return None
            if p[0]=='this':
                cl=s.cls(p[1])
                if g.cls is None or cl is None: return None
                if inst and inst[0]=='inst':
                    v=s.instfield(cl,inst,p[2][0])
                elif f.cls and f.cls.key==p[1]: return None
                else:
                    v=s.instfield(cl,('inst',('cls',p[1]),('o',())),p[2][0])
                for q in p[2][1:]: v=member(v,q)
                return v
        return fm

    # ---------------- tables: is this call a library call?
    def library(s,n,f):
        """-> list of (gives, verb, addr, lib)"""
        m=f.fm;name=n.name
        recv=n.kids[0] if n.kids and n.k=='call' else None
        out=[]
        if s.aws is not None and n.k=='call' and s.is_aws_file(m): out+=s.aws_call(n,f)
        if n.k!='call': return out
        lang=m.lang
        # WebClient: <client>.get().uri(x)
        if name=='uri' and recv is not None and recv.k=='call':
            c=recv;verb=None;root=None
            while c is not None and c.k=='call':
                if c.name in tables.VERBS: verb=S(c.name.upper());root=c.kids[0];break
                if c.name=='method': pos,_=s.args(c,f);verb=s.verbval(c.kids[1] if len(c.kids)>1 else None,f);root=c.kids[0];break
                c=c.kids[0] if c.kids else None
            if root is not None:
                v=s.ev(root,f)
                if v[0]=='inst' and v[1][0]=='webclient' or (v[0]=='u' and s.imports_match(m,'WebClient')):
                    pos,_=s.args(n,f)
                    if pos:
                        base=member(v[2],'baseURL') if v[0]=='inst' else UNDEF
                        return out+[('http',verb,s.join(base,pos[0]),'WebClient')]
        c=s.callee(n,f)
        t=c[0]
        if t=='lib':
            root,p=c[1],c[2]
            if root=='axios':
                if p==() or p==('request',):
                    pos,_=s.args(n,f)
                    a0=pos[0] if pos else UNDEF
                    if p==() and a0[0] in ('s','cat','set'): cfg=pos[1] if len(pos)>1 else ('o',());out+=s.axios(cfg,a0,None,('o',()))
                    else: out+=s.axios(a0,None,None,('o',()))
                elif len(p)==1 and p[0] in tables.VERBS+('postForm','putForm','patchForm'): out+=s.axiosm(n,f,p[0],('o',()))
            elif root=='fetch' and p==():
                pos,_=s.args(n,f)
                if pos:
                    for o in splits(pos[1] if len(pos)>1 else UNDEF):
                        out.append(('http',co(member(o,'method'),S('GET')),pos[0],'fetch'))
            elif root=='requests' and len(p)==1: out+=s.requests(n,f,p[0],UNDEF)
            elif root=='gohttp':
                if len(p)==1: out+=s.gohttp(n,f,p[0])
                elif len(p)==2 and p[0]=='DefaultClient': out+=s.gohttp(n,f,p[1])
        elif t=='meth':
            inst,meth=c[1],c[2];kind=inst[1][0];base=inst[2]
            if kind=='axios':
                if meth=='request': pos,_=s.args(n,f);out+=s.axios(pos[0] if pos else UNDEF,None,None,base)
                elif meth in tables.VERBS+('postForm','putForm','patchForm'): out+=s.axiosm(n,f,meth,base)
            elif kind=='requests': out+=s.requests(n,f,meth,member(base,'base_url'))
            elif kind=='gohttpclient': out+=s.gohttp(n,f,meth)
            elif kind=='angular':
                if meth in tables.VERBS:
                    pos,_=s.args(n,f)
                    if pos: out.append(('http',S(meth.upper()),pos[0],'HttpClient'))
                elif meth=='request':
                    pos,_=s.args(n,f)
                    if len(pos)>1: out.append(('http',pos[0],pos[1],'HttpClient'))
            elif kind=='resttemplate' and meth in tables.REST:
                pos,_=s.args(n,f)
                if pos:
                    v=tables.REST[meth]
                    verb=S(v) if v else s.verbval(n.kids[2] if len(n.kids)>2 else None,f)
                    out.append(('http',verb,pos[0],'RestTemplate'))
        elif t=='inst' and c[1][0]=='axios':
            pos,_=s.args(n,f)
            a0=pos[0] if pos else UNDEF
            if a0[0] in ('s','cat'): out+=s.axios(pos[1] if len(pos)>1 else ('o',()),a0,None,c[2])
            else: out+=s.axios(a0,None,None,c[2])
        return out
    def verbval(s,node,f):
        if node is None: return U('verb')
        d=s.dotted(node)
        if d and d.split('.')[-1] in ('GET','POST','PUT','PATCH','DELETE','HEAD','OPTIONS') and 'HttpMethod' in d: return S(d.split('.')[-1])
        return s.ev(node,f)
    def join(s,base,url):
        if base==UNDEF: return url
        if url[0]=='s' and re.match(r'^https?://',url[1]): return url
        return cat([pre(base),url])
    def axios(s,cfg,url,verb,inst):
        out=[]
        for c in splits(cfg):
            u=url if url is not None else member(c,'url')
            v=verb if verb is not None else co(member(c,'method'),co(member(inst,'method'),S('GET')))
            base=co(member(c,'baseURL'),member(inst,'baseURL'))
            if c==UNDEF and url is None: continue
            out.append(('http',v,s.join(base,u),'axios'))
        return out
    def axiosm(s,n,f,meth,inst):
        pos,_=s.args(n,f)
        if not pos: return []
        verb=S(meth.replace('Form','').upper())
        ci=2 if meth.startswith(('post','put','patch')) else 1
        return s.axios(pos[ci] if len(pos)>ci else ('o',()),pos[0],verb,inst)
    def requests(s,n,f,meth,base):
        pos,kw=s.args(n,f);kw=dict((e[1],e[2]) for e in kw)
        if meth in tables.VERBS:
            u=kw.get('url') or (pos[0] if pos else None)
            return [('http',S(meth.upper()),s.join(base,u),'requests')] if u else []
        if meth in ('request','stream'):
            v=kw.get('method') or (pos[0] if pos else U('verb'))
            u=kw.get('url') or (pos[1] if len(pos)>1 else None)
            return [('http',v,s.join(base,u),'requests')] if u else []
        return []
    def gohttp(s,n,f,meth):
        pos,_=s.args(n,f)
        if meth in ('Get','Head','Post','PostForm') and pos: return [('http',S({'PostForm':'POST'}.get(meth,meth.upper())),pos[0],'net/http')]
        if meth=='NewRequest' and len(pos)>1: return [('http',pos[0],pos[1],'net/http')]
        if meth=='NewRequestWithContext' and len(pos)>2: return [('http',pos[1],pos[2],'net/http')]
        return []
    def aws_call(s,n,f):
        name=n.name;norm=name.replace('_','').lower()
        recv=n.kids[0]
        lc={k.lower():v for k,v in s.aws.get('aliases',{}).items()}
        inputs=None;op=None
        if norm in ('send','sendasync') and len(n.kids)>1 and n.kids[1] is not None:
            a=n.kids[1]
            if a.k=='name':
                vals=a.name
                for anc in f.ancestors():
                    if a.name in anc.locals:
                        e=anc.locals[a.name][0][0]
                        if e is not None: a=e
                        break
            if a.k=='new' and a.name.endswith('Command'):
                o=lc.get(a.name.lower()) or a.name[:-7]
                op=s.awsops.get(o.lower())
                if op:
                    pos,_=s.args(a,f);inputs=pos[0] if pos else UNDEF
        if op is None:
            op=s.awsops.get(norm)
            dc=s.aws.get('document_client',{})
            pos,kw=None,None
            if op is None and name in dc and recv is not None:
                pos,kw=s.args(n,f)
                if pos and member(pos[0],'TableName') not in (UNDEF,) and pos[0][0]=='o': op=s.awsops.get(dc[name].lower());inputs=pos[0]
            if op is None: return s.aws_handle(n,f)
            if recv is None: return []
            if inputs is None:
                pos,kw=s.args(n,f) if pos is None else (pos,kw)
                if kw: inputs=('o',tuple(kw))
                else:
                    ks=n.kids[1:]
                    if ks and ks[-1] is not None and ks[-1].k=='function' and ks[-1].x<0:   # Java: r -> r.queueUrl(x)
                        g=s.fm(f.fm.fid).fns[-ks[-1].x-1]
                        inputs=('o',tuple(('k',c.name,(s.args(c,g)[0] or [UNDEF])[0]) for c in g.calls))
                    else:
                        if f.fm.lang=='go' and len(pos)>2 and pos[-1][0]!='o': return []   # not the SDK's (ctx, input)
                        os_=[p for p in pos if p[0] in ('o','p')]
                        if f.fm.lang=='go' and len(pos)>1: inputs=pos[-1] if pos[-1][0]!='u' else (os_[-1] if os_ else None)
                        else: inputs=os_[0] if os_ else (pos[0] if pos else None)
                        if inputs is None: return []
        key=op['key'];rows=[]
        for one in splits(inputs):
            v=s.anycase(one,key)
            if v==UNDEF and op.get('other'): v=s.anycase(one,op['other'])
            if v==UNDEF and op.get('form')=='deep': v=s.deep(one,key)
            if v==UNDEF and op.get('default'): v=S(op['default'])
            if v==UNDEF:
                if f.fm.lang=='java' and one[0] in ('s','set'): v=one
                else: continue
            rows.append(('aws',S(op['op']),v,'aws '+op['service']))
        return rows
    def anycase(s,o,key):
        if o[0]=='o':
            for e in reversed(o[1]):
                if e[0]=='k' and e[1].lower() in (key.lower(),'with'+key.lower()): return e[2]
                if e[0]=='sp':
                    r=s.anycase(e[1],key)
                    if r!=UNDEF: return r
            return UNDEF
        if o[0] in ('p','this'): return member(o,key)
        if o[0]=='alt': return alt([s.anycase(x,key) for x in o[1]])
        return UNDEF
    def deep(s,o,key,d=0):
        if d>3 or o[0]!='o': return UNDEF
        for e in o[1]:
            v=e[-1]
            if e[0]=='k' and e[1].lower()==key.lower(): return v
            r=s.deep(v,key,d+1)
            if r!=UNDEF: return r
        return UNDEF
    def aws_handle(s,n,f):
        recv=n.kids[0]
        hops=[h for h in s.aws.get('handle_ops',[]) if h['method']==n.name]
        if not hops or recv is None: return []
        e=recv
        d=s.dotted(recv)
        if d and '.' not in d:
            for anc in f.ancestors():
                if d in anc.locals: e=anc.locals[d][0][0];break
        elif d and d.startswith('self.') and f.cls:
            fl=f.cls.fields.get(d[5:])
            if fl: e=fl[0][0]
        if e is None or isinstance(e,tuple) or e.k!='call': return []
        kind=s.aws['handles'].get(e.name)
        for h in hops:
            if h['handle']==kind:
                pos,_=s.args(e,f)
                op={'write':'PutItem','read':'Query','send':'SendMessage' if kind=='queue' else 'Publish','receive':'ReceiveMessage'}[h['access']]
                return [('aws',S(op),pos[0] if pos else U('handle'),'aws handle')]
        return []

    # ---------------- rows, facts, the list of work
    def note_lost(s,reason,fn,origin):
        k=(fn.key,reason,origin)
        if k not in s.lostseen: s.lostseen.add(k);s.lost[reason]+=1
    def where(s,fn):
        a=fn
        # R3: a helper inside a function that graph.db does not know belongs to that function
        while a.parent is not None and (not a.name or (a.borrowed and a.parent.parent is not None)): a=a.parent
        if a.parent is None: return (a.fm.path,'',0)
        r=s.ix.node_name(a.gid) if a.gid and not a.borrowed else None
        return (a.fm.path,a.name,r[1] if r else a.line)
    def emit(s,row,fn):
        """finish a row at fn: open places become their default, else {}"""
        def close(v):
            t=v[0]
            if t=='co':
                a=close(v[1]);b=close(v[2])
                return b if a[0]=='u' else a
            if t in ('p','this'): return U('a parameter' if t=='p' else 'a field nobody sets')
            if t=='cat': return cat([close(x) for x in v[1]])
            if t=='alt': return alt([close(x) for x in v[1]])
            return v
        verb=close(row.verb);addr=close(row.addr)
        if row.gives=='http':
            verbs=[]
            for t,c in expandc(verb):
                if len(t)==1 and t[0][0]=='set' and t[0][1].split('.')[-1] in ('GET','POST','PUT','PATCH','DELETE'): x=t[0][1].split('.')[-1]
                elif len(t)==1 and t[0][0]=='t' and t[0][1].upper() in ('GET','POST','PUT','PATCH','DELETE','HEAD','OPTIONS'): x=t[0][1].upper()
                else: x='ANY'
                verbs.append((x,c))
        else: verbs=[(verb[1],{})]
        seen=set()
        for t,c in expandc(addr):
            for v,cv in verbs:
                if any(cv.get(k,c[k])!=c[k] for k in c): continue
                if row.gives=='http':
                    path,tail=path_of(t)
                    if not re.search(r'[A-Za-z0-9]',path.replace('{}','')):
                        s.note_lost(s.why(addr),fn,row.origin);continue
                else:
                    if all(x[0]=='?' for x in t): s.note_lost('aws: '+s.why(addr),fn,row.origin);continue
                    path=''.join(x[1] if x[0]=='t' else ('${%s}'%x[1] if x[0]=='set' else '{}') for x in t);tail=False
                w=s.where(fn)
                key=(w[0],w[1],w[2],row.gives,v,path)
                info=s.facts.get(key)
                if info is None or row.depth<info['depth']:
                    s.facts[key]={'depth':row.depth,'how':'tail' if tail else 'seen','lib':row.lib,'origin':row.origin,'gid':fn.gid,'moved':fn.gid!=row.origin}
    def why(s,v):
        r=set()
        def walk(x):
            if x[0]=='u': r.add(x[1])
            elif x[0] in ('cat','alt'):
                for y in x[1]: walk(y)
            elif x[0]=='set': r.add('a setting only')
            elif x[0]!='s': r.add(x[0])
        walk(v)
        return 'address unknown: '+(', '.join(sorted(r)) or 'no literal text')

    def known_parts(s,v):
        return [path_of(t)[0].replace('{}','') for t in expand(v)]
    def is_wrapper_row(s,row,fn,sites):
        """does the function only pass something on?"""
        ap=places(row.addr);vp=places(row.verb)
        if not ap and not vp: return False
        if vp and s.verb_open(row.verb): return True
        if ap:
            if row.gives!='http': return True
            if not all(re.search(r'[A-Za-z0-9]',p) for p in s.known_parts(row.addr)): return True
        # R3: the address or the verb has a part of its own: go up only when every caller hands a text in
        return s.all_text(fn,ap+vp,sites,{fn.key},0)
    def all_text(s,fn,ps,sites,seen,d):
        if not sites: return False
        for F,n,inst in sites[:40]:
            pos,kw=s.args(n,F)
            fm=s.binder(fn,pos,kw,F,inst)
            text=False;on=[]
            for p in ps:
                v=fm(p)
                if v is None: continue
                if any(x[0]=='t' and re.search(r'[A-Za-z]',x[1]) for t in expand(v) for x in t): text=True
                on+=[q for q in places(v) if q[0]=='p' and q[1]==F.key]
            if not text:
                if not on or d>=4: return False
                if F.key in seen: continue    # a circle: nothing new
                seen.add(F.key)
                if not s.all_text(F,on,s.sites(F),seen,d+1): return False
        return True
    def text_arrives(s,fn,ps,sites,seen,d):
        for F,n,inst in sites[:40]:
            pos,kw=s.args(n,F)
            fm=s.binder(fn,pos,kw,F,inst)
            on=[]
            for p in ps:
                v=fm(p)
                if v is None: continue
                if any(x[0]=='t' and re.search(r'[A-Za-z]',x[1]) for t in expand(v) for x in t): return True
                on+=[q for q in places(v) if q[0]=='p' and q[1]==F.key]
            if on and d<4 and F.key not in seen:
                seen.add(F.key)
                if s.text_arrives(F,on,s.sites(F),seen,d+1): return True
        return False
    def verb_open(s,v):
        if v[0] in ('p','this'): return True
        if v[0]=='alt': return any(s.verb_open(x) for x in v[1])
        return False

    def add(s,row,fn):
        """a row made at fn"""
        while not fn.name and fn.parent is not None and fn.parent.parent is not None:
            inner=fn.key
            def gone(p): return U('parameter of a callback') if p[0]=='p' and p[1]==inner else None
            row=Row(row.gives,subst(row.verb,gone),subst(row.addr,gone),row.depth,row.origin,row.lib);fn=fn.parent
        if not places(row.verb) and not places(row.addr): s.emit(row,fn);return
        if row.depth>=MAXDEPTH: s.lost['deeper than 6']+=1;s.emit(row,fn);return
        d=s.summary[fn.key]
        k=row.key()
        if k in d: return
        if len(d)>=32: s.lost['more than 32 rows of one function']+=1;return
        d[k]=row
        if fn.key not in s.queued: s.queued.add(fn.key);s.queue.append(fn.key)

    def scan(s,fid):
        """the library calls of one file"""
        m=s.fm(fid)
        for f in m.fns:
            for n in f.calls:
                rows=s.library(n,f)
                if rows:
                    s.direct.add((f.key,id(n)))
                    s.fnseen.add(f.key)
                for gives,verb,addr,lib in rows:
                    s.add(Row(gives,verb,addr,0,f.gid,lib),f)

    # ---- callers
    def refs(s,F,n,g):
        """does call n in F mean function g?  -> (True, instance)"""
        if n.k!='call': return None
        c=s.callee(n,F)
        for x in (c[1] if c[0]=='alt' else [c]):
            if x[0]=='fn' and x[1]==g.key: return (None,)
            if x[0]=='bound' and x[1]==g.key: return (x[2],)
        return None
    def sites(s,g):
        r=s.sitecache.get(g.key)
        if r is None: s.sitecache[g.key]=[];r=s.sitecache[g.key]=s.sites_(g)
        return r
    def sites_(s,g):
        out=[];seen=set()
        top=g
        # names under which g can be asked for
        name=g.name
        if g.gid is not None and not g.borrowed and g.parent is not None:
            cs=s.ix.callers(g.gid)
            if len(cs)>3000: cs=cs[:100];s.stat['many callers cut']+=1
            for src,line,kind in cs:
                fid=s.ix.node_file(src)
                if fid not in s.ix.files: continue
                if is_test(s.ix.files[fid][0]) and not is_test(g.fm.path): s.stat['callers in test code left']+=1;continue
                M=s.fm(fid)
                fs=M.bygid.get(src,[])
                cands=[(F,n) for F in fs for n in F.calls if n.line==line and n.k=='call']
                named=[c for c in cands if c[1].name==name]
                if not named and len(cands)>1:
                    named=[c for c in cands if s.refs(c[0],c[1],g)]
                use=named or cands[:1]
                if not use: s.stat['link without a call in the tree']+=1
                for F,n in use:
                    if (F.key,id(n)) not in seen:
                        r=s.refs(F,n,g)
                        if not r and n.kids[0] is not None and s.callee(n,F)[0] in ('lib','meth'): continue
                        seen.add((F.key,id(n)));out.append((F,n,r[0] if r else None));s.stat['site by link']+=1
        # calls the links do not have: through objects, instances, modules
        files={g.fm.fid}
        if g.fm.lang in ('typescript','python'):
            files|=set(s.ix.importers(g.fm.fid))
            for f2 in list(files):
                if f2!=g.fm.fid and s.fm(f2).exports: files|=set(s.ix.importers(f2))
        for fid in files:
            if is_test(s.ix.files[fid][0]) and not is_test(g.fm.path): continue
            names=s.ix.callnames.get(fid,())
            if name and not g.cls and fid!=g.fm.fid and name not in names and not s.ix.imports.get(fid): continue
            M=s.fm(fid)
            for F in M.fns:
                for n in F.calls:
                    if n.k!='call' or (F.key,id(n)) in seen: continue
                    if name and n.name!=name and not (n.name in M.imports): continue
                    r=s.refs(F,n,g)
                    if r: seen.add((F.key,id(n)));out.append((F,n,r[0]));s.stat['site by value']+=1
        return out
    def passed(s,g):
        """calls that hand g on as a value: [(F, call, argument number)]"""
        out=[]
        if not g.name: return out
        for fid in {g.fm.fid}|set(s.ix.importers(g.fm.fid)):
            M=s.fm(fid)
            for F in M.fns:
                for n in F.calls:
                    if n.k!='call': continue
                    for i,a in enumerate(n.kids[1:]):
                        d=s.dotted(a)
                        if d and d.split('.')[-1]==g.name:
                            v=s.ev(a,F)
                            if v[0] in ('fn','bound') and v[1]==g.key: out.append((F,n,i))
        return out

    def apply(s,g,row,F,pos,kw,inst,depth):
        fm=s.binder(g,pos,kw,F,inst)
        verb=subst(row.verb,fm);addr=subst(row.addr,fm)
        s.add(Row(row.gives,verb,addr,depth,row.origin,row.lib),F)

    def carriers(s,fid):
        """does the file give out an object that carries rows (an instance of a library)?"""
        m=s.fm(fid)
        for name,defs in m.top.locals.items():
            e=defs[0][0]
            if e is not None and e.k in ('call','new','name'):
                if s.lookup(name,m.top)[0]=='inst': return True
        for cl in m.classes.values():
            for name,ds in cl.fields.items():
                e=ds[0][0]
                if not isinstance(e,tuple) and e.k in ('call','new') and s.ev(e,ds[0][1])[0]=='inst': return True
        return False
    def run(s,seed):
        todo=collections.deque(seed);seen=set(seed)
        while todo:
            fid=todo.popleft();s.scan(fid)
            if s.fm(fid).lang in ('typescript','python') and s.carriers(fid):
                s.stat['carrier files']+=1
                for f2 in s.ix.importers(fid):
                    if f2 not in seen: seen.add(f2);todo.append(f2);s.stat['importers of carriers']+=1
        s.stat['seed files']=len(seed)
        rounds=collections.Counter()
        while s.queue:
            key=s.queue.popleft();s.queued.discard(key)
            g=s.fn(key);rows=list(s.summary[key].values())
            s.stat['rounds']+=1
            sites=s.sites(g)
            passed=s.passed(g)
            for row in rows:
                if not s.is_wrapper_row(row,g,sites) and not passed:
                    s.emit(row,g);continue
                if not sites and not passed:
                    s.emit(row,g)
                    s.note_lost('a wrapper nobody calls',g,row.origin)
                    continue
                if not s.is_wrapper_row(row,g,sites) and passed: s.emit(row,g)
                for F,n,inst in sites:
                    a=(key,row.key(),F.key,id(n))
                    if a in s.applied: continue
                    s.applied.add(a);s.fnseen.add(F.key)
                    pos,kw=s.args(n,F)
                    combos=[[]]
                    for v in pos: combos=[c+[x] for c in combos for x in splits(v)][:MAXALT]
                    for c in combos:
                        s.apply(g,row,F,c,kw,inst,row.depth+1)
                for F,n,i in passed:
                    # the receiver of the value calls it: bind with what it passes
                    c=s.callee(n,F)
                    if c[0] not in ('fn','bound'): s.note_lost('passed to code outside',g,row.origin);continue
                    H=s.fn(c[1])
                    if i>=len(H.params): continue
                    outer,okw=s.args(n,F)
                    for H2 in H.fm.fns:
                        if H not in H2.ancestors(): continue
                        for n2 in H2.calls:
                            if n2.k=='call' and n2.name==H.params[i][0] and n2.kids[0] is None:
                                pos,kw=s.args(n2,H2)
                                hb=s.binder(H,outer,okw,F,None)
                                pos=[subst(v,hb) for v in pos]
                                s.fnseen.add(F.key)
                                s.apply(g,row,F,pos,kw,None,row.depth+2)
