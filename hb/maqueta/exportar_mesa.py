import sys,os
from PIL import Image
D,E=sys.argv[1],sys.argv[2]
for m in('desayuno','almuerzo','antojo'):
    f=f'{D}{E}{m}.png'
    if os.path.exists(f):
        i=Image.open(f).convert('RGB')
        for a,s in((1400,''),(800,'-800')): i.resize((a,a),Image.LANCZOS).save(f'/home/claude/web/hb/public/img/mesa-{m}{s}.webp',quality=82,method=6)
