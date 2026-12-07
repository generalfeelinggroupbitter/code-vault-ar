import json
F={'0':["111","101","101","101","101","101","111"],'1':["010","110","010","010","010","010","111"],'2':["111","001","001","111","100","100","111"],'3':["111","001","001","111","001","001","111"],'4':["101","101","101","111","001","001","001"],'5':["111","100","100","111","001","001","111"],'6':["111","100","100","111","101","101","111"],'7':["111","001","001","010","010","010","010"],'8':["111","101","101","111","101","101","111"],'9':["111","101","101","111","001","001","111"]}
def digits(num,x0,y0,s=13,gap=28):
    out=[];x=x0
    for ch in num:
        for r,row in enumerate(F[ch]):
            for c,v in enumerate(row):
                if v=='1': out.append(f'<rect x="{x+c*s}" y="{y0+r*s}" width="{s}" height="{s}"/>')
        x+=3*s+gap
    return '<g fill="#ffffff">'+''.join(out)+'</g>'
def R(x,y,w,h,f): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}"/>'
def obj(kind,acc):
    X,Y=215,180  # box 110x130
    if kind=="cart":
        return R(X,Y,110,130,"#1a1a1a")+R(X+8,Y,94,122,"#9a9aa2")+R(X+8,Y,94,8,"#b7b7bf")+R(X+22,Y+20,66,60,"#1a1a1a")+R(X+30,Y+28,50,44,"#f5f5f0")+R(X+38,Y+36,34,8,acc)+''.join(R(X+16+i*16,Y+114,8,8,"#d9b44a") for i in range(5))
    if kind=="cartcat":
        p="#f4a6c6";pd="#d9819f";k="#1a1a1a"
        s=R(X,Y,110,130,k)+R(X+8,Y,94,122,p)+R(X+8,Y,94,8,"#f9c8dc")+R(X+94,Y+8,8,114,pd)+R(X+20,Y+18,70,72,k)+R(X+27,Y+25,56,58,"#ffffff")
        px=[(35,32,4,4),(39,36,4,4),(43,40,4,4),(71,32,4,4),(67,36,4,4),(63,40,4,4),(35,36,4,22),(71,36,4,22),(47,40,16,4),(39,58,4,8),(67,58,4,8),(43,66,24,4),(43,48,5,5),(62,48,5,5),(53,56,4,4)]
        s+="".join(R(X+a,Y+b,c,d,k) for a,b,c,d in px)
        return s+R(X+20,Y+96,70,8,pd)+"".join(R(X+16+i*16,Y+114,8,8,"#d9b44a") for i in range(5))
    if kind=="trophy":
        g="#e0b23a";d="#b8891c"
        return R(X+15,Y+10,80,10,d)+R(X+20,Y+20,70,50,g)+R(X+5,Y+25,15,10,g)+R(X+90,Y+25,15,10,g)+R(X+5,Y+35,10,15,g)+R(X+95,Y+35,10,15,g)+R(X+30,Y+70,50,10,g)+R(X+45,Y+80,20,20,d)+R(X+25,Y+100,60,10,g)+R(X+15,Y+110,80,15,"#1a1a1a")+f'<text x="{X+55}" y="{Y+55}" text-anchor="middle" font-family="monospace" font-weight="700" font-size="26" fill="#1a1a1a">#1</text>'
    if kind=="daifuku":
        w="#fbf7f0";s="#e6dccb"
        return R(X+25,Y+30,60,10,w)+R(X+15,Y+40,80,10,w)+R(X+5,Y+50,100,50,w)+R(X+15,Y+100,80,10,w)+R(X+5,Y+90,100,10,s)+R(X+15,Y+100,80,10,s)+R(X+5,Y+112,100,8,"#1a1a1a")+''.join(R(X+20+i*18,Y+55+(i%2)*12,4,4,"#ffffff") for i in range(5))+R(X+40,Y+65,30,12,"#e2557a")
    if kind=="star":
        y="#ffd43b";o="#e8a400"
        return R(X+50,Y+10,10,20,y)+R(X+40,Y+30,30,20,y)+R(X+5,Y+50,100,15,y)+R(X+20,Y+65,70,15,y)+R(X+25,Y+80,60,15,y)+R(X+20,Y+95,25,15,y)+R(X+65,Y+95,25,15,y)+R(X+15,Y+110,15,10,o)+R(X+80,Y+110,15,10,o)+R(X+45,Y+60,6,8,"#1a1a1a")+R(X+59,Y+60,6,8,"#1a1a1a")
    if kind=="ticket":
        t="#f5f5f0"
        return R(X,Y+20,110,90,"#1a1a1a")+R(X+6,Y+26,98,78,t)+R(X,Y+55,8,20,acc)+R(X+102,Y+55,8,20,acc)+''.join(R(X+70,Y+30+i*12,4,6,"#9a9aa2") for i in range(6))+f'<text x="{X+38}" y="{Y+62}" text-anchor="middle" font-family="monospace" font-weight="700" font-size="14" fill="#1a1a1a">ADMIT</text><text x="{X+38}" y="{Y+82}" text-anchor="middle" font-family="monospace" font-weight="700" font-size="14" fill="#e80012">ONE</text>'
    if kind=="mic":
        return R(X+35,Y+5,40,10,"#5c5c66")+R(X+30,Y+15,50,40,"#8a8a96")+''.join(R(X+36+i*10,Y+20,4,30,"#5c5c66") for i in range(4))+R(X+35,Y+55,40,10,"#5c5c66")+R(X+50,Y+65,10,35,"#1a1a1a")+R(X+30,Y+100,50,10,"#1a1a1a")+R(X+15,Y+110,80,15,"#d9b44a")
def card(num,name,bg,dark,light,acc,kind,l1,l2):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="20 20 340 320" width="680" height="640" shape-rendering="crispEdges">
<rect x="20" y="20" width="340" height="320" fill="{bg}"/>
<g fill="{dark}"><rect x="20" y="20" width="340" height="10"/><rect x="20" y="330" width="340" height="10"/><rect x="20" y="20" width="10" height="320"/><rect x="350" y="20" width="10" height="320"/></g>
<g fill="{light}"><rect x="44" y="44" width="8" height="8"/><rect x="320" y="52" width="8" height="8"/><rect x="300" y="300" width="8" height="8"/><rect x="52" y="296" width="8" height="8"/></g>
{digits(num,62,62)}
<g fill="{acc}"><rect x="290" y="62" width="40" height="10"/><rect x="290" y="82" width="30" height="10"/></g>
<rect x="45" y="180" width="140" height="44" fill="#1a1a1a"/>
<text x="115" y="210" text-anchor="middle" font-family="monospace" font-weight="700" font-size="{22 if len(name)<=6 else 18 if len(name)<=8 else 15}" letter-spacing="{6 if len(name)<=6 else 3}" fill="#ffffff">{name}</text>
<rect x="45" y="240" width="140" height="70" fill="{dark}"/>
<text x="115" y="268" text-anchor="middle" font-family="monospace" font-size="13" fill="#ffffff">{l1}</text>
<text x="115" y="292" text-anchor="middle" font-family="monospace" font-weight="700" font-size="{16 if len(l2)<=10 else 13}" letter-spacing="1" fill="{acc}">{l2}</text>
{obj(kind,acc)}
</svg>'''
A=[("mew","151","MEW","#7b2cbf","#5a189a","#c77dff","#f8a5d1","cartcat","snuck in with","300 BYTES"),
("rhydon","112","RHYDON","#8d6e4a","#5e4630","#b89a74","#ffd8a8","trophy","the first one","EVER DRAWN"),
("pikachu","025","PIKACHU","#e8a400","#b07c00","#ffd43b","#fff3bf","daifuku","started out as","A DAIFUKU"),
("clefairy","035","CLEFAIRY","#d6336c","#a61e4d","#f783ac","#ffdeeb","star","nearly the","MASCOT"),
("lugia","249","LUGIA","#1971c2","#0b4f8a","#74c0fc","#d0ebff","ticket","first seen in","A MOVIE"),
("wobbuffet","202","WOBBUFFET","#3b5bdb","#2541a8","#91a7ff","#dbe4ff","mic","named after","A COMEDIAN")]
for a in A:
    open(f"db/dyk/{a[0]}-v2.svg","w").write(card(*a[1:]))
j=json.load(open("db/dyk.json"))
for p in j["posts"]:
    if not p["photo"]: p["photo"]=p["id"]+"-v2.svg"
json.dump(j,open("db/dyk.json","w"),ensure_ascii=False,indent=1)
