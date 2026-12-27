import sys,json,base64,gzip,re,glob,os
src,dst=sys.argv[1],sys.argv[2]
t=open(src).read(); b=re.search(r'BEGIN([A-Za-z0-9+/=]+)END',t).group(1)
A=json.loads(gzip.decompress(base64.b64decode(b)))
NOISE={'holo','reverse','sword','shield','star','promo','black','scarlet','violet','sun','moon','swsh','sm','sv','xy','japanese','english','pokemon','evolution','mega','the','of','and','ex'}
def key(i):
    p=i.split('-'); num=p[-1] if re.search(r'\d',p[-1]) else ''
    num=re.sub(r'^[a-z]*0*','',num) or num
    w=frozenset(x for x in p[:-1] if x not in NOISE and not x.isdigit())
    return w,num
MARK={'staff','prerelease','championships','championship','world','worlds','test','print','error','trophy','winner','finalist','german','french','spanish','italian','portuguese','korean','chinese','traditional','simplified','indonesian','thai','japanese','1st','cosmos','shadowless','reverse','symbol','double','inverted','stamp','delta'}
ex={}
for f in glob.glob('db/cards/*.json'):
    i=os.path.basename(f)[:-5]; ex.setdefault(key(i)[1],[]).append((key(i)[0],i))
keep=[];drop=[]
for a in A:
    w,n=key(a[0]); hit=None
    if n:
        for ew,eid in ex.get(n,[]):
            if eid==a[0]: hit=None; break
            if ew and (ew<=w or w<=ew) and len(ew&w)>=2 and (set(eid.split('-'))&MARK)==(set(a[0].split('-'))&MARK): hit=eid; break
    (drop if hit else keep).append((a,hit))
print('keep',len(keep),'drop',len(drop))
for a,h in drop: print('  DUP',a[0],'~',h)
raw=json.dumps([a for a,_ in keep]).encode()
open(dst,'w').write('BEGIN'+base64.b64encode(gzip.compress(raw)).decode()+'END')
