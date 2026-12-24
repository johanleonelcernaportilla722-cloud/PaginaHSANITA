# Recorta los renders, crea los webp y guarda las posiciones de los cuartos
import json,sys
from PIL import Image
D='/home/claude/maqueta/'; H='/home/claude/web/hb/'
a=Image.open(D+'dia.png'); b=Image.open(D+'noche.png'); W=a.width
bb=a.getbbox(); pad=int(W*.012); bb=(max(0,bb[0]-pad),max(0,bb[1]-pad),min(W,bb[2]+pad),min(a.height,bb[3]+pad))
for n,i in(('dia',a),('noche',b)):
    c=i.crop(bb).convert('RGBA')
    for ancho,suf,q in((1600,'',86),(900,'-900',84)):
        c.resize((min(ancho,c.width),round(c.height*min(ancho,c.width)/c.width)),Image.LANCZOS).save(f'{H}public/img/edificio-{n}{suf}.webp',quality=q,method=6)
j=json.load(open(D+'dia.json')); k=1000/W; ox,oy=bb[0]*k,bb[1]*k; e=1000/((bb[2]-bb[0])*k)
f=lambda p:[round((p[0]-ox)*e,1),round((p[1]-oy)*e,1)]
json.dump({'vb':[1000,round((bb[3]-bb[1])*k*e)],'cuartos':{x:[f(p) for p in v] for x,v in j['cuartos'].items()},'luces':[f(p) for p in j['luces']]},open(H+'src/data/maqueta.json','w'))
