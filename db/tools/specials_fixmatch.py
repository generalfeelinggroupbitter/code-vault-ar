import json,glob,sys
note=sys.argv[1]
MARK=['TEST PRINT','DISCO','COSMOS','NO OPAQUE','MAKE-READY','MATCHPRINT','SPECTRATECH','WITHOUT TEXT','PARTIAL PRINT','TROPHY','STAFF','PRERELEASE','WINNER','ERROR','MISPRINT','PRIZE','CHAMPIONSHIP','WORLDS','1ST PLACE','2ND PLACE','3RD PLACE','TOP 8','FINALIST','JUDGE','SIGNED','SPANISH','FRENCH','GERMAN','ITALIAN','KOREAN','CHINESE','PORTUGUESE']
n=0
for f in glob.glob('db/cards/*.json'):
    d=json.load(open(f))
    if d.get('note')!=note: continue
    nm=d['name'].upper().replace('"','')
    m=list(d['match'])
    for w in MARK:
        if w in nm and not any(w in x for x in m): m.append(w)
    if m!=d['match']:
        d['match']=m; s=json.dumps(d,indent=1,ensure_ascii=False)+'\n'; open(f,'w').write(s); n+=1
print('fixed',n)
