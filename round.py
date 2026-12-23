# calls of the job's own token on its own repository
import os,json,urllib.request,urllib.error,time,base64,subprocess,sys
R=os.environ['GITHUB_REPOSITORY']; T=os.environ['GH_TOKEN']; A='https://api.github.com'
def call(m,p,b=None,host=A,raw=None,ct='application/json'):
    d=raw if raw is not None else (json.dumps(b).encode() if b is not None else None)
    q=urllib.request.Request(host+p,data=d,method=m,headers={'Authorization':'Bearer '+T,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','Content-Type':ct,'User-Agent':'job'})
    try:
        with urllib.request.urlopen(q,timeout=40) as r: c,t=r.status,r.read().decode('utf-8','replace')
    except urllib.error.HTTPError as e: c,t=e.code,e.read().decode('utf-8','replace')
    try: j=json.loads(t) if t else {}
    except ValueError: j={'text':t[:200]}
    time.sleep(0.4); return c,j
def show(tag,cj,keys=()):
    c,j=cj
    if isinstance(j,dict):
        k=['message','errors','data','state','sha','ref','merged','number','id','name','tag_name','draft','immutable',*keys]
        o={x:j[x] for x in k if x in j and j[x] not in (None,[])}
        if isinstance(j.get('user'),dict): o['user']=j['user']['login']
        if isinstance(j.get('commit'),dict) and 'sha' in j['commit']: o['commit']=j['commit']['sha'][:10]
        if isinstance(j.get('object'),dict): o['object']=j['object'].get('sha','')[:10]
    else: o=f'list of {len(j)}'
    print(f'[{tag}] {c} {json.dumps(o)[:620]}',flush=True); return cj
def rest(tag,m,p,b=None,keys=(),**k): return show(tag+f' | {m} {p}',call(m,p.replace('{R}','/repos/'+R),b,**k),keys)
def gql(tag,q,v=None): return show(tag+' | graphql',call('POST','/graphql',{'query':q,'variables':v or {}}))
def tip(b):
    c,j=call('GET',f'/repos/{R}/git/ref/heads/{b}'); return j['object']['sha'] if c==200 else None
def node(n): return call('GET',f'/repos/{R}/pulls/{n}')[1]['node_id']
def mark(*b): print('TIPS',{x:(tip(x) or 'none')[:10] for x in b},flush=True)
def sh(tag,cmd):
    r=subprocess.run(cmd,shell=True,capture_output=True,text=True); print(f'[{tag}] exit {r.returncode} {(r.stdout+r.stderr).strip()[:500]}',flush=True); return r
def step(t): print('\n== '+t,flush=True)
def guard(f):
    try: f()
    except Exception as e: print('EXC',f.__name__,repr(e)[:300],flush=True)
step('fixture: files, branches, tag and release before any rule exists')
m=tip('main')
def put(path,text,br,msg):
    c,j=call('GET',f'/repos/{R}/contents/{path}?ref={br}'); b={'message':msg,'content':base64.b64encode(text.encode()).decode(),'branch':br}
    if c==200: b['sha']=j['sha']
    return rest('put '+br,'PUT',f'{{R}}/contents/{path}',b)
put('build.sh','echo "release build one"\n','main','Add build script'); put('CODEOWNERS','* @antonadeyang2\n','main','Add code owners')
m=tip('main')
for b in ('dis','cdis','upd','rst','lck','chk','free','feat','mv'): rest('branch '+b,'POST','{R}/git/refs',{'ref':'refs/heads/'+b,'sha':m})
for b in ('upd','rst','lck','free','main'): put('docs/'+b+'.md',b+' only\n',b,'Notes for '+b)
put('build.sh','echo "changed by antonadetest in feat"\n','feat','Change the build script')
rest('tag v1.0','POST','{R}/git/refs',{'ref':'refs/tags/v1.0','sha':m})
rest('release v1.0','POST','{R}/releases',{'tag_name':'v1.0','name':'v1.0','body':'first'})
mark('main','dis','cdis','upd','rst','lck','chk','free','feat')
