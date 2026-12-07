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
    import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
    from dyk_art2 import KINDS
    if kind in KINDS: return KINDS[kind](acc)
    if kind=="cart":
        return R(X,Y,110,130,"#1a1a1a")+R(X+8,Y,94,122,"#9a9aa2")+R(X+8,Y,94,8,"#b7b7bf")+R(X+22,Y+20,66,60,"#1a1a1a")+R(X+30,Y+28,50,44,"#f5f5f0")+R(X+38,Y+36,34,8,acc)+''.join(R(X+16+i*16,Y+114,8,8,"#d9b44a") for i in range(5))
    if kind=="cartcat":
        p="#f4a6c6";pd="#d9819f";k="#1a1a1a"
        s=R(X,Y,110,130,k)+R(X+8,Y,94,122,p)+R(X+8,Y,94,8,"#f9c8dc")+R(X+94,Y+8,8,114,pd)+R(X+20,Y+18,70,72,k)+R(X+27,Y+25,56,58,"#ffffff")
        px=[(35,32,4,4),(39,36,4,4),(43,40,4,4),(71,32,4,4),(67,36,4,4),(63,40,4,4),(35,36,4,22),(71,36,4,22),(47,40,16,4),(39,58,4,8),(67,58,4,8),(43,66,24,4),(43,48,5,5),(62,48,5,5),(53,56,4,4)]
        s+="".join(R(X+a,Y+b,c,d,k) for a,b,c,d in px)
        return s+R(X+20,Y+96,70,8,pd)+"".join(R(X+16+i*16,Y+114,8,8,"#d9b44a") for i in range(5))
    if kind=="dino":   # Rhydon: the first sketch was a dinosaur, on paper with a pencil
        k="#1a1a1a";pa="#f5f5f0"
        s=R(X,Y+10,110,110,k)+R(X+5,Y+15,100,100,pa)+"".join(R(X+5,Y+30+i*20,100,2,"#c9d6ea") for i in range(4))
        px=[(25,70,50,25),(65,55,20,20),(80,50,15,10),(90,55,6,6),(15,80,12,8),(8,88,10,6),(30,95,8,15),(60,95,8,15),(70,45,6,10),(40,62,8,8),(52,62,8,8)]
        s+="".join(R(X+a,Y+b,c,d,"#6b5a45") for a,b,c,d in px)+R(X+86,Y+58,4,4,k)
        return s+R(X+70,Y+100,40,8,"#ffd43b")+R(X+105,Y+100,8,8,"#e2557a")+R(X+62,Y+102,8,4,k)
    if kind=="squirrel":   # Pikachu: began as a daifuku; Nishida had a squirrel in mind, not a mouse
        w="#fbf7f0";s2="#e6dccb";b="#a8642a";k="#1a1a1a"
        s=R(X+0,Y+70,70,10,w)+R(X-5,Y+80,80,30,w)+R(X-5,Y+100,80,10,s2)+R(X+0,Y+112,70,6,k)+"".join(R(X+5+i*14,Y+86+(i%2)*8,4,4,"#ffffff") for i in range(5))
        s+=R(X+75,Y+20,20,25,b)+R(X+90,Y+10,15,20,b)+R(X+70,Y+45,30,40,b)+R(X+65,Y+80,40,10,b)+R(X+72,Y+30,8,8,b)+R(X+80,Y+52,6,6,k)+R(X+92,Y+12,6,6,"#c98a4b")
        return s
    if kind=="moon":   # Clefairy: the moon-and-star fairy that nearly became the mascot
        m="#fff3bf";y="#ffd43b";k="#1a1a1a"
        s=R(X+30,Y+10,40,10,m)+R(X+20,Y+20,30,10,m)+R(X+10,Y+30,30,50,m)+R(X+20,Y+80,30,10,m)+R(X+30,Y+90,40,10,m)
        s+=R(X+75,Y+30,8,24,y)+R(X+67,Y+38,24,8,y)+R(X+60,Y+70,6,16,y)+R(X+55,Y+75,16,6,y)+R(X+90,Y+80,4,4,"#ffffff")+R(X+15,Y+108,80,14,k)
        return s+f'<text x="{X+55}" y="{Y+119}" text-anchor="middle" font-family="monospace" font-weight="700" font-size="10" fill="#ffd43b">MASCOT?</text>'
    if kind=="reel":   # Lugia: born in a movie
        k="#1a1a1a";g="#9a9aa2"
        s=R(X+10,Y+5,60,60,k)+R(X+15,Y+10,50,50,g)+R(X+35,Y+30,10,10,k)+R(X+22,Y+17,10,10,k)+R(X+48,Y+17,10,10,k)+R(X+22,Y+43,10,10,k)+R(X+48,Y+43,10,10,k)
        s+=R(X+40,Y+65,70,40,k)+"".join(R(X+44+i*14,Y+68,6,5,"#f5f5f0")+R(X+44+i*14,Y+97,6,5,"#f5f5f0") for i in range(5))+R(X+46,Y+76,58,18,"#74c0fc")
        return s+R(X+5,Y+110,100,14,"#e80012")+f'<text x="{X+55}" y="{Y+121}" text-anchor="middle" font-family="monospace" font-weight="700" font-size="10" fill="#ffffff">NOW SHOWING</text>'
    if kind=="stage":   # Wobbuffet: a comedian's catchphrase
        k="#1a1a1a"
        s=R(X+25,Y,60,8,"#fff3bf")+R(X+15,Y+8,80,8,"#fff3bf")+R(X+5,Y+16,100,6,"#fff8d6")
        s+=R(X+45,Y+30,20,20,"#8a8a96")+R(X+48,Y+33,14,14,"#5c5c66")+R(X+52,Y+50,6,45,k)+R(X+38,Y+95,34,6,k)
        s+=R(X,Y+101,110,6,"#b85c10")+R(X,Y+107,110,18,"#8a4a10")+R(X+70,Y+55,38,26,"#ffffff")+R(X+75,Y+81,8,6,"#ffffff")
        return s+f'<text x="{X+89}" y="{Y+72}" text-anchor="middle" font-family="monospace" font-weight="700" font-size="9" fill="#1a1a1a">SO NANSU!</text>'
    if kind=="desk":   # Snorlax: modelled on a Game Freak designer
        k="#1a1a1a"
        s=R(X+10,Y+20,70,50,k)+R(X+15,Y+25,60,38,"#74c0fc")+R(X+40,Y+70,10,12,k)+R(X+25,Y+82,40,6,k)
        s+=R(X,Y+90,110,8,"#8a4a10")+R(X+5,Y+98,8,27,"#5e3410")+R(X+97,Y+98,8,27,"#5e3410")+R(X+80,Y+70,22,20,"#f5f5f0")+R(X+84,Y+66,14,6,"#e2557a")
        return s+f'<text x="{X+90}" y="{Y+14}" text-anchor="middle" font-family="monospace" font-weight="700" font-size="14" fill="#ffffff">Zzz</text>'
    if kind=="easel":   # Charizard: the Base Set art by Mitsuhiro Arita
        k="#1a1a1a";w="#8a4a10"
        s=R(X+20,Y+5,8,115,w)+R(X+82,Y+5,8,115,w)+R(X+10,Y+15,90,70,k)+R(X+15,Y+20,80,60,"#f5f5f0")
        s+=R(X+25,Y+50,60,25,"#ff8a3d")+R(X+40,Y+35,30,15,"#ff6b2b")+R(X+50,Y+28,10,8,"#ffd43b")+R(X+10,Y+85,90,8,w)
        return s+R(X+95,Y+60,6,40,"#d9b44a")+R(X+95,Y+52,6,8,"#e80012")
    if kind=="pudding":   # Jigglypuff: Japanese name Purin = custard pudding
        c="#ffd98a";b="#8a4a10";k="#1a1a1a"
        s=R(X+30,Y+20,50,12,b)+R(X+25,Y+32,60,10,b)+R(X+20,Y+42,70,25,c)+R(X+15,Y+67,80,25,c)+R(X+10,Y+92,90,10,"#e8b65a")
        return s+R(X+5,Y+102,100,8,"#f5f5f0")+R(X+15,Y+110,80,6,"#d8d8d8")+R(X+40,Y+24,8,4,"#c98a4b")
    if kind=="contest":   # Pikachu Illustrator: prize for a 1998 drawing contest, only 39 given out
        k="#1a1a1a"
        s=R(X+5,Y+15,70,95,k)+R(X+10,Y+20,60,85,"#f5f5f0")+"".join(R(X+18,Y+32+i*14,44,3,"#c9d6ea") for i in range(5))
        s+=R(X+70,Y+10,8,70,"#ffd43b")+R(X+70,Y+80,8,8,"#f2c38f")+R(X+72,Y+88,4,4,k)+R(X+70,Y+4,8,6,"#e2557a")
        return s+R(X+80,Y+60,26,26,"#e80012")+R(X+85,Y+65,16,16,"#ffd43b")+R(X+84,Y+86,8,24,"#e80012")+R(X+96,Y+86,8,24,"#e80012")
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
("rhydon","112","RHYDON","#8d6e4a","#5e4630","#b89a74","#ffd8a8","dino","the first one","EVER DRAWN"),
("pikachu","025","PIKACHU","#e8a400","#b07c00","#ffd43b","#fff3bf","squirrel","started out as","A DAIFUKU"),
("clefairy","035","CLEFAIRY","#d6336c","#a61e4d","#f783ac","#ffdeeb","moon","nearly the","MASCOT"),
("lugia","249","LUGIA","#1971c2","#0b4f8a","#74c0fc","#d0ebff","reel","first seen in","A MOVIE"),
("wobbuffet","202","WOBBUFFET","#3b5bdb","#2541a8","#91a7ff","#dbe4ff","stage","named after","A COMEDIAN"),
("snorlax","143","SNORLAX","#2b7a78","#1b5655","#7fc8c6","#c3f0ee","desk","modelled on","A DESIGNER"),
("charizard","006","CHARIZARD","#e8590c","#b3430a","#ff8a3d","#ffe8cc","easel","painted by","M. ARITA"),
("jigglypuff","039","JIGGLYPUFF","#e64980","#b3285e","#f783ac","#ffe3ee","pudding","its name means","PUDDING"),
("illustrator","025","ILLUSTRATOR","#f08c00","#b36b00","#ffc078","#fff4e6","contest","only 39 ever","GIVEN AWAY")]
for a in A:
    open(f"db/dyk/{a[0]}-v3.svg","w").write(card(*a[1:]))
j=json.load(open("db/dyk.json"))
for p in j["posts"]:
    if not p["photo"]: p["photo"]=p["id"]+"-v3.svg"
json.dump(j,open("db/dyk.json","w"),ensure_ascii=False,indent=1)
