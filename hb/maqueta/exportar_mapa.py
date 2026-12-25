import sys,json,shutil
from PIL import Image
D=sys.argv[1]; J=sys.argv[2]; H='/home/claude/web/hb/'
for n,f in(('dia',sys.argv[3]),('noche',sys.argv[4])):
    i=Image.open(D+f).convert('RGB')
    for a,s,q in((1800,'',80),(1000,'-1000',80)): i.resize((a,int(a*.9)),Image.LANCZOS).save(f'{H}public/img/mapa-{n}{s}.webp',quality=q,method=6)
shutil.copy(J,H+'src/data/mapa.json')
