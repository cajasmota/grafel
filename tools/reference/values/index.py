"""What the prototype reads: graph.db (functions, links) and syntax.facts (imports, saved trees)."""
import sqlite3, os, collections, mmap, struct, re
import wire, trees

class Index:
    def __init__(s, folder, src=None, lower=None):
        s.db=sqlite3.connect('file:'+folder+'/graph.db?mode=ro',uri=True)
        s.folder=folder;s.src=src;s.lower=lower
        s.langs=s.db.execute("select value from meta where key='langs'").fetchone()[0]
        s.langs=(s.langs.decode() if isinstance(s.langs,bytes) else s.langs).split()
        s.files={}      # fid -> (path,lang,filenode)
        s.bypath={}
        for fid,path,lang,node in s.db.execute('select id,path,lang,node from file'):
            s.files[fid]=(path,lang,node);s.bypath[(lang,path)]=fid
        s.imports={};s.exports={};s.callnames={};s.zrow={};s.mm={}
        for lang in s.langs:
            p=f'{folder}/{lang}/syntax.facts'
            if not os.path.exists(p): continue
            f=open(p,'rb');m=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ);s.mm[lang]=m
            off=0
            while off+4<=len(m):
                n=struct.unpack_from('<I',m,off)[0]
                s._scan(lang,m[off+4:off+4+n],off+4,n);off+=4+n
        s.trees=collections.OrderedDict();s.read=set()
        s._suffix=None
    def _scan(s,lang,d,off,n):
        path,i=wire.st(d,0);fid=s.bypath.get((lang,path.decode('utf-8','replace')))
        if fid is None: return
        imps=[];exps=[];names=set();uv=wire.uv
        L=len(d)
        while i<L:
            k=d[i];i+=1
            for _ in range(4):
                while d[i]&128:i+=1
                i+=1
            sp=[]
            for _ in range(3):
                c=d[i]
                if c<128: i+=1;sp.append((i,c));i+=c
                else: c,i=uv(d,i);sp.append((i,c));i+=c
            if k==73 or k==69:  # I E
                t=tuple(d[a:a+b].decode('utf-8','replace') for a,b in sp)
                (imps if k==73 else exps).append(t)
            elif k==67 or k==78:  # C N
                a,b=sp[0];names.add(d[a:a+b].decode('utf-8','replace'))
            elif k==90: s.zrow[fid]=(lang,off+sp[0][0],sp[0][1],off+sp[1][0],sp[1][1])
        s.imports[fid]=imps;s.exports[fid]=exps;s.callnames[fid]=names
    def tree(s,fid):
        t=s.trees.get(fid)
        if t is not None: s.trees.move_to_end(fid);return t
        path,lang,_=s.files[fid]
        if fid in s.zrow:
            lang,ao,al,bo,bl=s.zrow[fid];m=s.mm[lang]
            t=trees.decode(m[ao:ao+al],m[bo:bo+bl])
        else: t=trees.N('file')
        s.read.add(fid)
        s.trees[fid]=t
        if len(s.trees)>300: s.trees.popitem(last=False)
        return t
    # ---- graph
    def funcs(s,fid):
        # Java and TypeScript nodes name their file; Go and Python nodes only hang under the file's node
        return s.db.execute("""with recursive u(id) as (select ? union all select n.id from node n join u on n.owner=u.id)
            select n.id,n.name,n.line,n.len from u join node n on n.id=u.id where n.kind=4 order by n.ord""",(s.files[fid][2],)).fetchall()
    def callers(s,gid):
        return s.db.execute('select l.src,l.line+coalesce((select n.line from node n where n.id=l.src),0),l.kind from link l where l.dst=? and l.kind in (1,10)',(gid,)).fetchall()
    def links_from(s,gid):
        return s.db.execute('select l.line+coalesce((select n.line from node n where n.id=l.src),0),n.name,l.dst from link l join node n on n.id=l.dst where l.src=? and l.kind in (1,10)',(gid,)).fetchall()
    _nf=None
    def node_file(s,gid):
        if s._nf is None: s._nf={v[2]:f for f,v in s.files.items() if v[2]}
        g=gid
        for _ in range(12):
            if g in s._nf: return s._nf[g]
            r=s.db.execute('select file,owner from node where id=?',(g,)).fetchone()
            if not r: return None
            g=r[0] if r[0] in s._nf else r[1]
    def node_name(s,gid):
        r=s.db.execute('select name,line,file from node where id=?',(gid,)).fetchone()
        return r
    # ---- modules
    def suffixes(s):
        if s._suffix is None:
            s._suffix=collections.defaultdict(list)
            for fid,(path,lang,_) in s.files.items():
                stem=os.path.splitext(path)[0].split('/')
                if stem[-1] in ('index','__init__'): names=[stem[:-1],stem]
                else: names=[stem]
                for st in names:
                    for i in range(len(st)):
                        s._suffix[(lang,'/'.join(st[i:]))].append(fid)
        return s._suffix
    def resolve(s,fid,mod):
        path,lang,_=s.files[fid]
        if lang=='typescript':
            m=re.sub(r'\.(js|jsx|ts|tsx|mjs|cjs)$','',mod)
            if m.startswith('.'):
                m=os.path.normpath(os.path.join(os.path.dirname(path),m))
                if m=='.': m='index'
            else:
                m=re.sub(r'^[@~]/','',m)
                if '/' not in m and m==mod: 
                    c=[f for f in s.suffixes().get((lang,'src/'+m),[])]
                    return c[0] if len(c)==1 else None
        elif lang=='python':
            dots=len(mod)-len(mod.lstrip('.'))
            m=mod.lstrip('.').replace('.','/')
            if dots:
                base=os.path.dirname(path)
                for _ in range(dots-1): base=os.path.dirname(base)
                m=os.path.join(base,m) if m else base
        else: return None
        c=s.suffixes().get((lang,m),[])
        if not c: return None
        if len(c)==1: return c[0]
        def common(f):
            a=s.files[f][0].split('/');b=path.split('/');n=0
            while n<min(len(a),len(b)) and a[n]==b[n]:n+=1
            return (-n,len(s.files[f][0]))
        return sorted(c,key=common)[0]
    _rev=None
    def importers(s,fid):
        if s._rev is None:
            s._rev=collections.defaultdict(set)
            for f,imps in s.imports.items():
                if s.files[f][1] not in ('typescript','python'): continue
                for a,b,c in imps:
                    t=s.resolve(f,b)
                    if t and t!=f: s._rev[t].add(f)
                    elif s.files[f][1]=='python' and c and c!='*':
                        t=s.resolve(f,b+'.'+c)
                        if t: s._rev[t].add(f)
                for a,b,c in s.exports.get(f,[]):
                    if b:
                        t=s.resolve(f,b)
                        if t: s._rev[t].add(f)
        return s._rev.get(fid,())
