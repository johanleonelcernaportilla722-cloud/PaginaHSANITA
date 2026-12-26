# Mesa servida vista desde arriba. uso: python3 mesa.py desayuno|almuerzo|antojo ancho muestras salida
# Los platos salen vacíos: la web coloca encima la foto real de cada comida.
import bpy, math, sys, json, random
from mathutils import Vector
MOM,RW,SPP,OUT=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
random.seed(3); bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; C=S.collection
# posiciones en la imagen (0-1000, y hacia abajo) y radio exterior del plato
PLATOS={'desayuno':[(318,300,215),(716,430,205),(352,728,205)],
        'almuerzo':[(222,238,184),(776,232,184),(224,740,184),(778,744,184)],
        'antojo':[(338,352,232),(700,672,216)]}[MOM]
P=lambda x,y,z=0:((x-500)/100,(500-y)/100,z)
def mat(name,col,rough=.5,coat=0,sss=0,emit=None,es=0,trans=0,metal=0,ior=1.45):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for k,v in(('Base Color',(*col,1)),('Roughness',rough),('Coat Weight',coat),('Subsurface Weight',sss),('Transmission Weight',trans),('Metallic',metal),('IOR',ior)): b.inputs[k].default_value=v
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=es
    return m
def nod(m): return m.node_tree,next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def ruido(m,c2,scale,stretch=(1,1,1),bump=0,detail=8,coord='Object',lo=.35,hi=.65):
    nt,b=nod(m); tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; r=nt.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].position=lo; r.color_ramp.elements[1].position=hi; r.color_ramp.elements[0].color=b.inputs['Base Color'].default_value; r.color_ramp.elements[1].color=(*c2,1)
    nt.links.new(tc.outputs[coord],mp.inputs[0]); nt.links.new(mp.outputs[0],n.inputs['Vector']); nt.links.new(n.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color'])
    if bump: q=nt.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value=bump; q.inputs['Distance'].default_value=.03; nt.links.new(n.outputs[0],q.inputs['Height']); nt.links.new(q.outputs[0],b.inputs['Normal'])
    return m
def objeto(v,f,m,smooth=True,sub=0,loc=(0,0,0),rot=(0,0,0),esc=(1,1,1)):
    me=bpy.data.meshes.new('m'); me.from_pydata(v,[],f); o=bpy.data.objects.new('m',me); C.objects.link(o); me.materials.append(m); o.location=loc; o.rotation_euler=rot; o.scale=esc
    if smooth: me.shade_smooth()
    if sub: k=o.modifiers.new('s','SUBSURF'); k.levels=k.render_levels=sub
    return o
def torno(perfil,m,loc,n=96,rot=(0,0,0),esc=(1,1,1)):      # sólido de revolución
    v=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for r,z in perfil for i in range(n)]; k=len(perfil)
    return objeto(v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k-1) for i in range(n)],m,True,0,loc,rot,esc)
def esfera(m,loc,r,esc=(1,1,1),rot=(0,0,0),n=32): return torno([(max(1e-4,r*math.sin(math.pi*i/n)),-r*math.cos(math.pi*i/n)) for i in range(n+1)],m,loc,48,rot,esc)
def caja(w,d,h,m,loc,rot=0,bev=.03):
    v=[(a*w/2,b*d/2,c*h) for a in(-1,1) for b in(-1,1) for c in(0,1)]; o=objeto(v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,True,0,loc,(0,0,rot)); k=o.modifiers.new('b','BEVEL'); k.width=bev; k.segments=3; return o
# ---- mesa de tablones ----
mad=ruido(mat('mad',(.115,.050,.022),.48,.12),(.27,.135,.062),2.2,(.55,7,7),.22,10,'Object',.3,.72)
nt,b=nod(mad); 
for i in range(-5,6):
    o=caja(16,1.62,.4,mad,(random.uniform(-3,3),i*1.66,-.4),0,.025)
    for vv in o.data.vertices: pass
    o.location.x+=random.uniform(-1,1)
    m2=mad.copy(); nt2,b2=nod(m2); mp=next(n for n in nt2.nodes if n.type=='MAPPING'); mp.inputs['Location'].default_value=(i*13.7,i*5.1,i*3.3); r=next(n for n in nt2.nodes if n.type=='VALTORGB'); k=random.uniform(.8,1.25)
    for e in r.color_ramp.elements: c=e.color; e.color=(c[0]*k,c[1]*k,c[2]*k,1)
    o.data.materials[0]=m2
caja(20,20,.1,mat('fondo',(.02,.009,.004),.9),(0,0,-.55),0,.01)
# ---- manta tejida ----
def manta(cx,cy,w,h,rot,paleta,seed):
    n1,n2=150,50; v=[];f=[]; rr=random.Random(seed)
    for i in range(n1+1):
        for j in range(n2+1):
            x=(i/n1-.5)*w; y=(j/n2-.5)*h; v.append((x,y+.02*math.sin(x*3+seed),.062+.007*math.sin(x*1.7+seed)*math.sin(y*1.3+1)+.004*math.sin(x*5+y*2)))
    f=[(i*(n2+1)+j,(i+1)*(n2+1)+j,(i+1)*(n2+1)+j+1,i*(n2+1)+j+1) for i in range(n1) for j in range(n2)]
    m=mat('manta',(1,1,1),.95); nt,b=nod(m); tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'],sp.inputs[0]); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=-h/2; mr.inputs['From Max'].default_value=h/2; nt.links.new(sp.outputs['Y'],mr.inputs[0]); r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; e=r.color_ramp.elements
    franjas=[]; p=0
    while p<.5: a=rr.choice([.018,.018,.03,.045,.07]); franjas.append((p,rr.choice(paleta))); p+=a
    franjas=franjas[:15]; pos=[q for q in franjas]+[(1-franjas[i+1][0] if i+1<len(franjas) else .5,franjas[i][1]) for i in range(len(franjas)-1,-1,-1)]; pos=sorted(pos)[:31]
    e[0].position=pos[0][0]; e[0].color=(*pos[0][1],1); e[1].position=pos[1][0]; e[1].color=(*pos[1][1],1)
    for q,c in pos[2:]: x=e.new(min(1,q)); x.color=(*c,1)
    nt.links.new(mr.outputs[0],r.inputs[0])
    w1=nt.nodes.new('ShaderNodeTexWave'); w1.bands_direction='X'; w1.inputs['Scale'].default_value=9; w2=nt.nodes.new('ShaderNodeTexWave'); w2.bands_direction='Y'; w2.inputs['Scale'].default_value=9
    for w_ in(w1,w2): nt.links.new(tc.outputs['Object'],w_.inputs['Vector'])
    mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; nt.links.new(w1.outputs['Fac'],mu.inputs[0]); nt.links.new(w2.outputs['Fac'],mu.inputs[1]); bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.55; bu.inputs['Distance'].default_value=.02; nt.links.new(mu.outputs[0],bu.inputs['Height']); nt.links.new(bu.outputs[0],b.inputs['Normal'])
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['Factor'].default_value=.35; nt.links.new(r.outputs[0],mx.inputs['A']); nt.links.new(mu.outputs[0],mx.inputs['B']); nt.links.new(mx.outputs['Result'],b.inputs['Base Color'])
    objeto(v,f,m,True,0,P(cx,cy),(0,0,rot))
    fl=mat('fleco',(.70,.60,.44),.95)
    for s in(-1,1):
        for j in range(int(h/.09)): y=-h/2+.05+j*.09; a=rr.uniform(-.25,.25); q=[(s*w/2,y,.03),(s*(w/2+.16),y+a*.1,.03),(s*(w/2+.32),y+a*.25,.015)]; vv=[(X,Y+d,Z+k) for X,Y,Z in q for d,k in((-.018,0),(0,.02),(.018,0))]; objeto(vv,[(0,3,4,1),(1,4,5,2),(3,6,7,4),(4,7,8,5)],fl,True,0,P(cx,cy),(0,0,rot))
ROJO,VINO,TURQ,AZUL,ORO,CREMA,NARA,VERDE=(.42,.030,.030),(.17,.012,.03),(.02,.27,.28),(.012,.07,.16),(.72,.40,.06),(.72,.62,.45),(.60,.17,.03),(.05,.17,.05)
if MOM=='desayuno': manta(500,505,14,4.6,math.radians(-7),[TURQ,CREMA,ORO,AZUL,CREMA,NARA],5)
elif MOM=='almuerzo': manta(500,490,14,3.7,math.radians(90),[ROJO,ORO,VINO,CREMA,NARA,TURQ],8)
else: manta(500,520,14,4.4,math.radians(42),[VINO,ORO,ROJO,CREMA,NARA,AZUL],12)
# ---- platos ----
CER={'desayuno':[((.80,.78,.72),(.03,.30,.33))]*3,'almuerzo':[((.80,.77,.70),(.45,.05,.03)),((.03,.22,.26),(.75,.70,.60)),((.80,.77,.70),(.03,.20,.24)),((.55,.20,.07),(.80,.72,.58))],'antojo':[((.80,.77,.70),(.62,.36,.07)),((.05,.05,.07),(.62,.36,.07))]}[MOM]
for (x,y,r),(c1,c2) in zip(PLATOS,CER):
    R=r/100; cer=ruido(mat('cer',c1,.16,.6),tuple(min(1,k*1.08) for k in c1),3,(1,1,1)); loc=P(x,y,.05)
    torno([(.001,.04),(R*.60,.04),(R*.76,.06),(R*.80,.10),(R*.84,.19),(R*.99,.25),(R,.235),(R*.985,.21),(R*.82,.12),(R*.62,.0),(.001,.0)],cer,loc)
    filo=mat('filo',c2,.2,.6); torno([(R*.955,.2395),(R*.985,.2545),(R*1.004,.236),(R*.99,.205)],filo,loc); torno([(R*.862,.2065),(R*.880,.2135)],filo,loc)
# ---- objetos ----
metal=mat('metal',(.72,.70,.66),.22,metal=1); verdeL=ruido(mat('verdeL',(.10,.26,.02),.35,.3),(.20,.40,.04),3,bump=.12); pulpa=mat('pulpa',(.50,.62,.16),.25,.5,.3); blancoL=mat('blancoL',(.80,.84,.62),.5)
vidrio=mat('vidrio',(1,1,1),.03,trans=1); pan=ruido(mat('pan',(.50,.24,.075),.75,0,.1),(.72,.45,.19),2.4,bump=.25); lino=ruido(mat('lino',(.74,.70,.62),.95),(.66,.61,.52),40,bump=.3)
def limon(x,y,r=.34,rot=0): esfera(verdeL,P(x,y,r*.95+.05),r,(1.12,1,.95),(0,0,rot))
def medio(x,y,r=.34,rot=0):
    torno([(.001,.0)]+[(r*math.sin(a),r*.8*(1-math.cos(a))) for a in [math.pi/2*i/10 for i in range(1,11)]]+[(r*.97,r*.8+.01),(r*.90,r*.8+.012)],verdeL,P(x,y,.04)); torno([(r*.93,r*.8+.013),(r*.86,r*.8+.016)],blancoL,P(x,y,.04)); torno([(r*.88,r*.8+.012),(.001,r*.8+.012)],pulpa,P(x,y,.04))
    for i in range(9): a=rot+2*math.pi*i/9; o=caja(r*.86,.016,.012,blancoL,P(x,y,.04+r*.8+.012),a,.003); o.location.x+=math.cos(a)*r*.43; o.location.y+=math.sin(a)*r*.43
def aji(x,y,rot,c,l=1.25):
    m=mat('aji',c,.18,.7); n=20;k=14; v=[]
    for i in range(n+1):
        t=i/n; w=.155*l*(math.sin(math.pi*min(1,.18+t*.55))**1.0)*(1-t**3.2)+.004; px=t*l; py=.28*l*t*t
        v+=[(px,py+w*math.cos(2*math.pi*j/k),.17+w*math.sin(2*math.pi*j/k)) for j in range(k)]
    objeto(v,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n) for j in range(k)],m,True,0,P(x,y),(0,0,rot)); t=mat('tallo',(.06,.17,.025),.6); torno([(.10,0),(.10,.04),(.035,.08),(.03,.30),(.001,.31)],t,P(x,y,.17),16,(0,math.radians(-90),rot))
def cubierto(x,y,rot,tipo):
    L=2.5; n=30; v=[]; f=[]
    for i in range(n+1):
        t=i/n; X=t*L; w=.055+.03*(1-t) if t<.68 else .055
        if tipo=='cuchillo' and t>.45: w=.115*(1-max(0,(t-.9)/.1)**2)+.01
        if tipo=='cuchara' and t>.68: q=(t-.68)/.32; w=.055+.21*math.sin(math.pi*min(1,q*.92+.04))**.7
        if tipo=='tenedor' and t>.66: w=.055+.12*min(1,(t-.66)/.1)
        z=.06+.05*math.sin(math.pi*t)*(1 if tipo!='cuchillo' else 0)
        d=-.05*math.sin(math.pi*(t-.68)/.32) if tipo=='cuchara' and t>.68 else 0
        v+=[(X,-w,z+.02),(X,0,z+.03+d),(X,w,z+.02),(X,0,z-.01+d)]
    fin=n if tipo!='tenedor' else int(n*.80)
    for i in range(fin): a=4*i; f+=[(a,a+4,a+5,a+1),(a+1,a+5,a+6,a+2),(a+2,a+6,a+7,a+3),(a+3,a+7,a+4,a)]
    o=objeto(v,f,metal,True,0,P(x,y,.03),(0,0,rot))
    if tipo=='tenedor':
        for k in(-1.5,-.5,.5,1.5):
            yy=k*.088; vv=[]; 
            for i in range(6): t=.79+.21*i/5; w=.027*(1-.5*(i/5)); vv+=[(t*L,yy-w,.115),(t*L,yy+w,.115),(t*L,yy,.085)]
            objeto(vv,[q for i in range(5) for q in((3*i,3*i+3,3*i+4,3*i+1),(3*i+1,3*i+4,3*i+5,3*i+2),(3*i+2,3*i+5,3*i+3,3*i))],metal,True,0,P(x,y,.03),(0,0,rot))
def servilleta(x,y,rot,w=1.5,h=2.6,c=None):
    n=40; v=[]; 
    for i in range(n+1):
        for j in range(n+1): X=(i/n-.5)*w; Y=(j/n-.5)*h; v.append((X+.03*math.sin(Y*2.2),Y,.05+.03*math.sin(X*4+Y*1.3)+.02*math.sin(Y*5)))
    o=objeto(v,[(i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1) for i in range(n) for j in range(n)],c or lino,True,0,P(x,y),(0,0,rot)); k=o.modifiers.new('s','SOLIDIFY'); k.thickness=.05
def vaso(x,y,r,h,col,nivel=.8,espuma=None):
    liq=mat('liq',col,.08,.5); torno([(r*.80,0),(r*.84,.06),(r*.98,h),(r*1.03,h+.01),(r*1.06,h),(r*.92,.02),(r*.80,0)],vidrio,P(x,y,.05)); torno([(r*.96,h*nivel),(.001,h*nivel)],espuma or liq,P(x,y,.05)); torno([(r*.80,.07),(r*.955,h*nivel)],liq,P(x,y,.05))
def taza(x,y,col,rot=0):
    lo=mat('loza',(.80,.78,.72),.15,.6); az=mat('az',(.03,.30,.33),.2,.5); torno([(.001,.03),(.5,.03),(.78,.10),(.95,.16),(.96,.13),(.55,0),(.001,0)],lo,P(x,y,.05)); torno([(.90,.147),(.95,.167)],az,P(x,y,.05))
    torno([(.30,.06),(.45,.15),(.56,.45),(.60,.78),(.63,.79),(.66,.77),(.60,.40),(.48,.10),(.30,.05)],lo,P(x,y,.05)); torno([(.585,.66),(.001,.66)],mat('cafe',col,.06,.6),P(x,y,.05)); torno([(.588,.662),(.52,.665)],mat('crema',(.26,.11,.035),.3),P(x,y,.05))
    n,k=24,10; v=[]
    for i in range(n+1): a=-math.pi/2+math.pi*i/n; X=.62+.26*math.cos(a); Z=.45+.22*math.sin(a); v+=[(X+.055*math.cos(b)*math.cos(a),.055*math.sin(b),Z+.055*math.cos(b)*math.sin(a)) for b in [2*math.pi*j/k for j in range(k)]]
    objeto(v,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n) for j in range(k)],lo,True,0,P(x,y,.05),(0,0,rot))
def pancito(x,y,rot,s=1):
    esfera(pan,P(x,y,.24*s),.5*s,(1.25,.95,.52),(0,0,rot)); 
def cuenco(x,y,r,col,sc=9,c2=None):
    lo=mat('cu',(.055,.16,.17),.2,.5); torno([(.001,.05),(r*.6,.06),(r*.92,.32),(r,.42),(r*1.04,.41),(r*.98,.28),(r*.6,.0),(.001,0)],lo,P(x,y,.05)); torno([(r*.95,.34),(r*.6,.37),(.001,.39)],ruido(mat('sal',col,.25,.4),c2 or col,sc,bump=.6),P(x,y,.05))
def hoja(x,y,rot,l=.55,c=(.05,.20,.03)):
    n=10; v=[]
    for i in range(n+1): t=i/n; w=.26*l*math.sin(math.pi*t)**.8+.002; z=.09+.05*math.sin(math.pi*t); v+=[(t*l,-w,z+.03),(t*l,0,z),(t*l,w,z+.03)]
    objeto(v,[q for i in range(n) for q in((3*i,3*i+3,3*i+4,3*i+1),(3*i+1,3*i+4,3*i+5,3*i+2))],mat('hoja',c,.5),True,0,P(x,y),(0,0,rot))
def uvas(x,y,rot,n=34):
    m=mat('uva',(.10,.012,.05),.22,.4,.2); 
    for i in range(n): t=(i/n)**.8; a=random.uniform(-1,1)*(1-t)*.62; X=t*1.7; r=.17*random.uniform(.88,1.1); esfera(m,P(x+100*(X*math.cos(rot)-a*math.sin(rot)),y-100*(X*math.sin(rot)+a*math.cos(rot)),.2+random.uniform(0,.26)*(1-t)),r,n=14)
def vela(x,y,r=.36):
    torno([(r*.92,0),(r,.02),(r,.55),(r*.95,.56),(r*.93,.10),(.001,.06)],mat('vb',(.60,.25,.07),.12,.2,trans=.55),P(x,y,.05)); torno([(r*.90,.34),(.001,.32)],mat('cera',(.9,.72,.42),.4,0,.5,(1,.45,.10),.30),P(x,y,.05)); esfera(mat('llama',(1,.7,.3),.5,emit=(1,.55,.16),es=22),P(x,y,.52),.055,(1,1,1.9))
    l=bpy.data.lights.new('v','POINT'); l.energy=30; l.color=(1,.52,.18); l.shadow_soft_size=.10; o=bpy.data.objects.new('v',l); C.objects.link(o); o.location=P(x,y,.95)
if MOM=='desayuno':
    taza(612,112,(.035,.012,.004),math.radians(-25)); servilleta(912,150,math.radians(-12),1.35,2.5); cubierto(892,262,math.radians(78),'cuchillo'); cubierto(932,268,math.radians(78),'tenedor')
    pancito(648,722,.5,1.15); pancito(668,838,-.4,1.2); pancito(566,918,1.0,1.1); medio(800,872,.34,.3); medio(880,812,.33,1.1); limon(900,908,.38,.5); cuenco(852,700,.60,(.42,.06,.16),7,(.75,.55,.58)); hoja(752,770,.6); hoja(742,940,2.6); hoja(70,520,1.1); hoja(58,548,-.3); aji(50,928,.35,(.75,.24,.015),1.35)
elif MOM=='almuerzo':
    vaso(500,112,.56,1.15,(.085,.006,.035)); medio(545,232,.36,.2); limon(462,272,.36,.4); cuenco(500,492,.66,(.80,.34,.02),5,(.72,.28,.02)); aji(452,398,-.5,(.75,.24,.015),1.2); aji(556,650,-2.2,(.50,.02,.012),1.25); medio(470,752,.35,1.2); limon(535,800,.33,1.2); hoja(545,880,-.6); hoja(468,890,2.4); hoja(520,330,1.0,.4); cuenco(500,952,.50,(.50,.27,.10),14,(.70,.45,.20)); cubierto(60,488,math.radians(2),'tenedor'); cubierto(690,488,math.radians(-2),'cuchara')
else:
    vela(700,170,.42); vela(196,716,.40); vela(884,330,.32); uvas(520,62,-.35); vaso(340,846,.46,.75,(.80,.80,.62),.86,mat('esp',(.84,.82,.70),.8)); vaso(452,916,.46,.75,(.80,.80,.62),.86,mat('esp2',(.84,.82,.70),.8))
    am=mat('am',(.16,.035,.008),.5)
    for x,y in((340,846),(452,916)):
        for d in((-9,4),(7,-6),(4,9)): torno([(.05,0),(.001,.006)],am,P(x+d[0],y+d[1],.05+.75*.86+.004),16)
    medio(905,905,.34,.7); limon(822,944,.36); hoja(590,944,.5); medio(72,600,.33,.4); hoja(120,560,.9); hoja(610,250,.2); hoja(790,120,1.2); cuenco(80,90,.58,(.30,.12,.03),12,(.50,.26,.08))
# ---- luz ----
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); L={'desayuno':((.62,.72,.90),.62,(1,.86,.66),4.0,(-1.0,.75,.95),.05),'almuerzo':((.72,.80,.92),.70,(1,.96,.88),4.4,(-.45,.55,1.25),.03),'antojo':((.30,.24,.42),.42,(1,.52,.22),2.6,(-1.3,-.35,.48),.06)}[MOM]
bg.inputs[0].default_value=(*L[0],1); bg.inputs[1].default_value=L[1]; s=bpy.data.lights.new('s','SUN'); s.color=L[2]; s.energy=L[3]; s.angle=L[5]; o=bpy.data.objects.new('s',s); C.objects.link(o); o.rotation_euler=Vector(L[4]).to_track_quat('Z','Y').to_euler()
a=bpy.data.lights.new('a','AREA'); a.size=9; a.energy=170 if MOM!='antojo' else 90; a.color=L[2]; o=bpy.data.objects.new('a',a); C.objects.link(o); o.location=(-9,7,8); o.rotation_euler=Vector((-9,7,8)).to_track_quat('Z','Y').to_euler()
# hojas de palmera/ventana que dan sombra suave
if MOM!='antojo':
    som=mat('som',(.02,.05,.01),.9); d=Vector(L[4]).normalized()
    for k in range(2):
        for i in range(13):
            t=i/12; base=Vector(P(-60+k*160+t*330,-40+k*60+t*240*(1-.3*k),0))+d*9
            for sg in(-1,1): e=Vector((math.cos(-.65+sg*1.0),math.sin(-.65+sg*1.0),0))*(1.5*math.sin(math.pi*(.15+.8*t))); q=Vector((-e.y,e.x,0)).normalized()*.10; objeto([tuple(base-q),tuple(base+q),tuple(base+e)],[(0,1,2)],som,False)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); C.objects.link(co); S.camera=co; cam.type='ORTHO'; cam.ortho_scale=10; co.location=(0,0,30)
for ob in list(C.objects):
    if ob.data and getattr(ob.data,'materials',None) and ob.data.materials and ob.data.materials[0].name.startswith('som'): ob.visible_camera=False; ob.visible_glossy=False
S.render.resolution_x=S.render.resolution_y=RW; S.render.engine='CYCLES'; cy=S.cycles; cy.device='CPU'; cy.samples=SPP; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.02; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=8; cy.transmission_bounces=6; cy.sample_clamp_indirect=5; cy.caustics_reflective=False; cy.caustics_refractive=False
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure={'desayuno':.12,'almuerzo':.05,'antojo':.85}[MOM]
S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGB'; S.render.filepath=OUT; bpy.ops.render.render(write_still=True)
