# Maqueta 3D del Hostal Anita. uso: python3 edificio.py dia|noche ancho muestras salida
import bpy, math, sys, json, random
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view as w2c
MODO, RW, SPP, OUT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
NOCHE = MODO == 'noche'
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; C = S.collection
W, D, G, FH, NP = 7.0, 17.0, 3.4, 2.95, 4      # ancho, fondo, planta baja, alto de piso, pisos altos
TOP = G + FH*NP; PX = 4.0; YF = 4.2             # muro del pasillo, fondo del cuarto frontal
PLAN = {2:['familiar','recepcion','reservado','familiar'],3:['familiar','familiar','familiar'],
        4:['familiar','matrimonial','matrimonial','matrimonial'],5:['familiar','matrimonial','matrimonial','matrimonial']}

# ---------- materiales ----------
def mat(name, col, rough=.6, metal=0, spec=.5, emit=None, es=0, coat=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*col,1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Coat Weight'].default_value = coat
    if emit: b.inputs['Emission Color'].default_value = (*emit,1); b.inputs['Emission Strength'].default_value = es
    return m
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def coords(nt, a, b):
    g = nt.nodes.new('ShaderNodeNewGeometry'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); c = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(g.outputs['Position'], s.inputs[0]); nt.links.new(s.outputs[a], c.inputs[0]); nt.links.new(s.outputs[b], c.inputs[1]); return c.outputs[0]
def tiles(name, c1, c2, mortar, w, h, axes, rough=.3, off=0, msize=.012, bump=.25, coat=0, spec=.5):
    m = mat(name, c1, rough, coat=coat, spec=spec); nt = m.node_tree; b = bsdf(m)
    t = nt.nodes.new('ShaderNodeTexBrick'); t.offset = off; t.inputs['Scale'].default_value = 1
    t.inputs['Brick Width'].default_value = w; t.inputs['Row Height'].default_value = h; t.inputs['Mortar Size'].default_value = msize; t.inputs['Mortar Smooth'].default_value=.1
    t.inputs['Color1'].default_value=(*c1,1); t.inputs['Color2'].default_value=(*c2,1); t.inputs['Mortar'].default_value=(*mortar,1)
    nt.links.new(coords(nt,*axes), t.inputs['Vector'])
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3; n.inputs['Detail'].default_value = 6
    g = nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(g.outputs['Position'], n.inputs['Vector'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['Factor'].default_value=.28
    nt.links.new(t.outputs['Color'], mx.inputs['A']); nt.links.new(n.outputs[0], mx.inputs['B']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.01; bp.invert=True
    nt.links.new(t.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal']); return m
def ruido(m, c2, scale=5, detail=8, stretch=None, bump=0):
    nt=m.node_tree; b=bsdf(m); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail
    g=nt.nodes.new('ShaderNodeNewGeometry'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch or (1,1,1)
    nt.links.new(g.outputs['Position'],mp.inputs[0]); nt.links.new(mp.outputs[0],n.inputs['Vector'])
    r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].position=.65
    r.color_ramp.elements[0].color=b.inputs['Base Color'].default_value; r.color_ramp.elements[1].color=(*c2,1)
    nt.links.new(n.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color'])
    if bump:
        bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.02
        nt.links.new(n.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
    return m
M = dict(
 blanco=tiles('blanco',(.80,.80,.78),(.74,.75,.74),(.42,.42,.41),.32,.22,('X','Z'),.18,coat=.3),
 banda=tiles('banda',(.030,.042,.040),(.060,.075,.070),(.20,.21,.20),.30,.30,('X','Z'),.12,coat=.5),
 ladrillo=tiles('ladrillo',(.40,.165,.095),(.30,.115,.07),(.36,.31,.27),.26,.105,('Y','Z'),.9,off=.5,msize=.014,bump=.7),
 piso=tiles('piso',(.27,.085,.035),(.20,.06,.025),(.07,.025,.015),.16,1.3,('Y','X'),.28,off=.37,msize=.003,coat=.3),
 vereda=tiles('vereda',(.46,.45,.43),(.42,.41,.39),(.25,.24,.23),1.0,1.0,('X','Y'),.85,msize=.012),
 crema=mat('crema',(.76,.66,.44),.7), techo=mat('techo',(.82,.81,.78),.8), corte=ruido(mat('corte',(.62,.61,.58),.85),(.52,.51,.49),9),
 marron=mat('marron',(.20,.075,.045),.5), alum=mat('alum',(.78,.79,.80),.3,.3), madera=ruido(mat('madera',(.115,.022,.014),.28,coat=.4),(.18,.045,.025),4,8,(1,1,14)),
 mueble=ruido(mat('mueble',(.23,.10,.05),.4),(.33,.16,.08),4,8,(12,12,1)), melam=mat('melam',(.80,.80,.78),.35),
 sabana=mat('sabana',(.80,.82,.86),.9), almohada=mat('almohada',(.40,.53,.74),.9), cortina=mat('cortina',(.68,.58,.40),.9),
 tv=mat('tv',(.008,.008,.010),.12,coat=.6), negro=mat('negro',(.02,.02,.022),.4), asfalto=ruido(mat('asfalto',(.055,.055,.058),.95),(.085,.085,.088),30,8,bump=.4),
 borde=mat('borde',(.36,.35,.33),.9), puerta=mat('puerta',(.16,.022,.018),.32,coat=.4), base=mat('base',(.30,.29,.28),.9),
 cemento=ruido(mat('cemento',(.42,.41,.39),.9),(.34,.33,.31),2), maceta=mat('maceta',(.45,.17,.09),.8), hoja=ruido(mat('hoja',(.03,.11,.025),.55),(.07,.20,.04),6),
 letblanco=mat('letblanco',(.85,.86,.88),.35,emit=(1,.98,.94),es=1.6 if NOCHE else .0), letazul=mat('letazul',(.012,.018,.06),.35), letclaro=mat('letclaro',(.9,.9,.9),.4,emit=(1,1,1),es=1.5 if NOCHE else 0),
 lamp=mat('lamp',(1,1,1),.5,emit=(1,.80,.55),es=14 if NOCHE else 7), toalla=mat('toalla',(.75,.77,.78),.95), pantalla=mat('pantalla',(.9,.8,.6),.8,emit=(1,.68,.36),es=5 if NOCHE else 1.2))
def vidrio():
    m=bpy.data.materials.new('vidrio'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    o=nt.nodes.new('ShaderNodeOutputMaterial'); g=nt.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Color'].default_value=(.42,.62,1,1); g.inputs['Roughness'].default_value=.03
    d=nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs['Color'].default_value=(.012,.07,.42,1); t=nt.nodes.new('ShaderNodeBsdfTransparent'); t.inputs['Color'].default_value=(.35,.55,1,1) if not NOCHE else (.62,.75,1,1)
    a=nt.nodes.new('ShaderNodeMixShader'); a.inputs[0].default_value=.33; b=nt.nodes.new('ShaderNodeMixShader'); b.inputs[0].default_value=.22 if not NOCHE else .55
    nt.links.new(d.outputs[0],a.inputs[1]); nt.links.new(g.outputs[0],a.inputs[2]); nt.links.new(a.outputs[0],b.inputs[1]); nt.links.new(t.outputs[0],b.inputs[2]); nt.links.new(b.outputs[0],o.inputs[0]); return m
M['vidrio']=vidrio()
def colcha(name, c1, c2, c3, tipo):
    m=mat(name,c1,.85); nt=m.node_tree; b=bsdf(m); tc=nt.nodes.new('ShaderNodeTexCoord'); r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'
    if tipo=='raya':
        w=nt.nodes.new('ShaderNodeTexWave'); w.wave_type='BANDS'; w.bands_direction='DIAGONAL'; w.wave_profile='SAW'; w.inputs['Scale'].default_value=.46
        sm=nt.nodes.new('ShaderNodeMapping'); sm.inputs['Scale'].default_value=(1,1,0); nt.links.new(tc.outputs['Object'],sm.inputs[0]); nt.links.new(sm.outputs[0],w.inputs['Vector']); f=w.outputs['Fac']
        e=r.color_ramp.elements; e[0].position=0; e[0].color=(*c1,1); e[1].position=.47; e[1].color=(*c3,1)
        x=e.new(.53); x.color=(*c2,1); x=e.new(.94); x.color=(*c3,1)
    elif tipo=='flor':
        w=nt.nodes.new('ShaderNodeTexVoronoi'); w.inputs['Scale'].default_value=7; nt.links.new(tc.outputs['Object'],w.inputs['Vector']); f=w.outputs['Distance']
        e=r.color_ramp.elements; e[0].position=0; e[0].color=(*c3,1); e[1].position=.30; e[1].color=(*c1,1); x=e.new(.40); x.color=(*c2,1); x=e.new(.46); x.color=(*c1,1)
    else:
        w=nt.nodes.new('ShaderNodeTexBrick'); w.inputs['Scale'].default_value=1; w.offset=0; w.inputs['Brick Width'].default_value=.2; w.inputs['Row Height'].default_value=.2; w.inputs['Mortar Size'].default_value=.016
        mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,.785); nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],w.inputs['Vector']); f=w.outputs['Fac']
        e=r.color_ramp.elements; e[0].position=0; e[0].color=(*c1,1); e[1].position=.5; e[1].color=(*c3,1)
    nt.links.new(f,r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color']); return m
COL=[colcha('c1',(.010,.018,.12),(.42,.42,.50),(.80,.80,.84),'raya'),colcha('c2',(.16,.16,.19),(.45,.45,.48),(.72,.72,.74),'flor'),colcha('c3',(.02,.045,.17),(.3,.3,.4),(.70,.74,.82),'rombo')]

# ---------- formas ----------
def add(me,name,m):
    o=bpy.data.objects.new(name,me); C.objects.link(o)
    if m: o.data.materials.append(M[m] if isinstance(m,str) else m)
    return o
def box(x0,x1,y0,y1,z0,z1,m,bev=0,seg=2,sub=0):
    cx,cy,cz=(x0+x1)/2,(y0+y1)/2,(z0+z1)/2; a,b,c=(x1-x0)/2,(y1-y0)/2,(z1-z0)/2
    v=[(sx*a,sy*b,sz*c) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]; f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    me=bpy.data.meshes.new('b'); me.from_pydata(v,[],f); o=add(me,'b',m); o.location=(cx,cy,cz)
    if bev:
        k=o.modifiers.new('b','BEVEL'); k.width=bev; k.segments=seg; me.shade_smooth()
    if sub:
        k=o.modifiers.new('s','SUBSURF'); k.levels=k.render_levels=sub
    return o
def poly(pts,ext,m,mw):       # polígono 2D extruido, colocado con la matriz mw
    n=len(pts); v=[(x,y,0) for x,y in pts]+[(x,y,ext) for x,y in pts]
    f=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    me=bpy.data.meshes.new('p'); me.from_pydata(v,[],f); o=add(me,'p',m); o.matrix_world=mw; return o
def cyl(x,y,z0,z1,r,m,r2=None,n=28):
    me=bpy.data.meshes.new('c'); r2=r if r2 is None else r2; v=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z0) for i in range(n)]+[(r2*math.cos(2*math.pi*i/n),r2*math.sin(2*math.pi*i/n),z1) for i in range(n)]
    f=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]; me.from_pydata(v,[],f); o=add(me,'c',m); o.location=(x,y,0); return o
FUENTE=bpy.data.fonts.load('/tmp/op800.ttf')
def texto(t,mw,size,m,ext=.012,al='CENTER'):
    cu=bpy.data.curves.new('t','FONT'); cu.body=t; cu.font=FUENTE; cu.size=size; cu.extrude=ext; cu.align_x=al; cu.align_y='CENTER'; cu.materials.append(M[m]); o=bpy.data.objects.new('t',cu); C.objects.link(o); o.matrix_world=mw; return o
def ejes(ox,oy,oz,X,Y,Z): return Matrix(((X[0],Y[0],Z[0],ox),(X[1],Y[1],Z[1],oy),(X[2],Y[2],Z[2],oz),(0,0,0,1)))
CARA_X=((0,-1,0),(0,0,1),(-1,0,0)); CARA_Y=((1,0,0),(0,0,1),(0,-1,0))
def luz(x,y,z,sx,sy,e,col):
    l=bpy.data.lights.new('l','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=e; l.color=col; o=bpy.data.objects.new('l',l); C.objects.link(o); o.location=(x,y,z); return o
def cortina(y0,y1,z0,z1,x,eje='y'):
    n=90; v=[];f=[]
    for i in range(n+1):
        t=y0+(y1-y0)*i/n; w=.045*math.sin(i*.95)+.018*math.sin(i*.41+1)
        for z in(z0,z1): v.append((x+w,t,z) if eje=='y' else (t,x+w,z))
    for i in range(n): f.append((2*i,2*i+2,2*i+3,2*i+1))
    me=bpy.data.meshes.new('cur'); me.from_pydata(v,[],f); me.shade_smooth(); add(me,'cur','cortina')

# ---------- muebles ----------
CAB=[(-.5,0),(.5,0),(.5,.80)]+[(.5-t/24, .80+.05*(1 if t in(1,23) else 0)+.24*max(0,math.sin(math.pi*min(1,max(0,(t-3)/18))))**1.6) for t in range(1,24)]+[(-.5,.80)]
def cama(xc,yw,z,ancho,k):      # cabecera contra el muro del fondo (yw), pies hacia el frente
    yb=yw-.09; L=1.98
    poly([(a*(ancho+.12),b*1.22) for a,b in CAB],.07,'madera',ejes(xc,yb+.07,z,*CARA_Y))
    x0,x1=xc-ancho/2,xc+ancho/2
    box(x0-.03,x1+.03,yb-L-.06,yb-.05,z+.12,z+.34,'madera',.015)
    for x in(x0,x1): box(x-.045,x+.045,yb-L-.07,yb-L+.02,z,z+.36,'madera',.01)
    box(x0,x1,yb-L,yb-.04,z+.32,z+.56,'sabana',.05,4)
    box(x0-.05,x1+.05,yb-L-.05,yb-.60,z+.24,z+.62,COL[k],.07,5)
    for q in(-1,1):
        p=box(-.31,.31,-.17,.17,-.085,.085,COL[0] if k==0 else 'almohada',0,sub=3); p.scale=(1.18,1.25,1.35); p.location=(xc+q*ancho*.245,yb-.32,z+.71); p.rotation_euler=(math.radians(26),0,random.uniform(-.08,.08)); p.data.shade_smooth()
def velador(xc,yw,z):
    box(xc-.19,xc+.19,yw-.48,yw-.06,z,z+.50,'mueble',.008); box(xc-.21,xc+.21,yw-.50,yw-.05,z+.50,z+.53,'melam',.005)
    for h in(.14,.34): box(xc-.16,xc+.16,yw-.495,yw-.48,z+h-.08,z+h+.08,'melam',.004)
    cyl(xc,yw-.26,z+.53,z+.70,.022,'alum'); cyl(xc,yw-.26,z+.68,z+.88,.115,'pantalla',.075)
def cuadro(xc,yw,z): box(xc-.45,xc+.45,yw-.10,yw-.07,z+1.55,z+2.05,'madera',.01); box(xc-.40,xc+.40,yw-.108,yw-.09,z+1.60,z+2.0,ruido(mat('mar',(.05,.30,.42),.5),(.75,.60,.35),3,3,(1,1,5)))
def puerta(yc,z):
    box(PX-.03,PX+.01,yc-.42,yc+.42,z,z+2.08,'marron'); box(PX-.055,PX-.02,yc-.36,yc+.36,z,z+2.02,'madera',.008); cyl(PX-.08,yc+.28,z+.98,z+1.03,.03,'alum')
def tele(y,z): box(PX-.10,PX-.04,y-.5,y+.5,z+1.35,z+1.95,'tv',.012)
HOT={}; LUCES=[]
def cuarto(piso,pos,tipo,y0,y1):
    z=G+(piso-2)*FH+.10; zt=G+(piso-1)*FH-.12; yc=(y0+y1)/2; a=y1-y0
    if tipo=='familiar':
        k1,k2=[(0,0),(1,2),(2,1),(0,0),(2,2),(1,1)][(piso*2+pos)%6]
        cama(.95,y1,z,1.36,k1); cama(2.92,y1,z,1.36,k2); velador(1.93,y1,z); tele(y0+1.15,z)
        if a>4.5: puerta(y0+2.7,z); planta(3.6,y0+.45,z,.9)
    elif tipo=='matrimonial':
        cama(1.75,y1,z,1.52,[1,0,2][(piso+pos)%3]); velador(.68,y1,z); velador(2.82,y1,z); cuadro(1.75,y1,z); puerta(y0+.85,z); tele(y0+2.0,z)
    elif tipo=='recepcion':
        yd=y0+1.55
        box(.7,3.0,yd,yd+.5,z,z+1.02,'mueble',.01); box(.6,3.1,yd-.08,yd+.58,z+1.02,z+1.07,'melam',.01); box(.72,2.98,yd-.012,yd,z+.12,z+.92,'crema')
        box(1.5,2.0,yd+.25,yd+.29,z+1.16,z+1.48,'tv',.01); cyl(1.75,yd+.27,z+1.07,z+1.17,.05,'negro'); cyl(.95,yd+.25,z+1.07,z+1.30,.02,'alum'); cyl(.95,yd+.25,z+1.28,z+1.50,.13,'pantalla',.08)
        box(.9,2.8,y1-.10,y1-.06,z+1.05,z+1.50,'mueble',.01)
        for i in range(8):
            for j in range(2): cyl(1.05+i*.23,y1-.12,z+1.12+j*.19,z+1.23+j*.19,.022,'letblanco')
        texto('RECEPCIÓN',ejes(1.85,y1-.075,z+1.78,*CARA_Y),.36,'marron'); planta(3.5,y1-.5,z,1.0)
    else:
        for h in(.25,.75,1.25,1.75):
            box(.4,3.4,y1-.55,y1-.08,z+h,z+h+.035,'melam')
            for i in range(7): box(.48+i*.42,.82+i*.42,y1-.50,y1-.14,z+h+.035,z+h+.035+random.uniform(.12,.30),random.choice(['toalla','almohada','sabana']),.03,3)
        for x in(.4,3.4): box(x-.015,x+.015,y1-.55,y1-.08,z,z+2.0,'melam')
        puerta(y0+1.0,z)
    cyl(2.1,yc,zt-.05,zt,.20,'lamp'); e=(95 if NOCHE else 85)*(a/3.4)**.7; luz(2.0,yc,zt-.09,1.4,a*.55,e,(1,.80,.56) if NOCHE else (1,.92,.80))
    if pos==0:
        cortina(.35,1.25,z+.35,z+2.38,.42,'x'); cortina(2.9,4.0,z+.35,z+2.38,.42,'x')
        HOT[f'{piso}-0']=[(0,y1,z-.10),(0,-.02,z-.10),(W,-.02,z-.10),(W,-.02,zt+.12),(0,-.02,zt+.12),(0,y1,zt+.12)]
    else: HOT[f'{piso}-{pos}']=[(0,y1,z-.10),(0,y0,z-.10),(0,y0,zt+.12),(0,y1,zt+.12)]
def planta(x,y,z,s=1):
    cyl(x,y,z,z+.38*s,.15*s,'maceta',.21*s)
    for i in range(26):
        a=i*2.4; l=(.45+.35*random.random())*s; inc=random.uniform(.35,1.15); v=[];f=[]
        for j in range(6):
            t=j/5; r=l*t*math.sin(inc)*(.6+.6*t); h=.36*s+l*1.25*(t*math.cos(inc*.7)-.28*t*t*inc); w=.055*s*math.sin(math.pi*min(1,t*.92+.06))
            v+=[(x+r*math.cos(a)-w*math.sin(a),y+r*math.sin(a)+w*math.cos(a),z+h),(x+r*math.cos(a)+w*math.sin(a),y+r*math.sin(a)-w*math.cos(a),z+h)]
        for j in range(5): f.append((2*j,2*j+1,2*j+3,2*j+2))
        me=bpy.data.meshes.new('h'); me.from_pydata(v,[],f); me.shade_smooth(); add(me,'h','hoja')

# ---------- edificio ----------
for p in range(NP+1):
    z=G+p*FH; box(0,W,0,D,z-.12,z+.10,'corte')
    if p<NP: box(.0,PX,.12,D-.1,z+.10,z+.104,'piso')
    if p>0: box(0.01,PX,.1,D-.1,z-.125,z-.12,'techo')
for piso,tipos in PLAN.items():
    z0=G+(piso-2)*FH+.10; z1=G+(piso-1)*FH-.12
    box(PX,PX+.12,.1,D,z0,z1,'crema'); box(PX-.012,PX,.1,D,z1-.09,z1,'techo'); box(PX-.015,PX,.1,D,z0,z0+.10,'marron')
    box(0,W,D-.15,D,z0,z1,'crema')
    n=len(tipos)-1; seg=(D-.15-YF)/n; cor=[(.1,YF)]+[(YF+i*seg,YF+(i+1)*seg) for i in range(n)]
    for i,(a,b) in enumerate(cor):
        if i>0: box(0,.02,a-.06,a+.06,z0,z1,'corte'); box(.02,PX,a-.06,a+.06,z0,z1,'crema'); box(.02,PX,a-.072,a+.072,z0,z0+.10,'marron'); box(.02,PX,a-.07,a+.07,z1-.09,z1,'techo')
        cuarto(piso,i,tipos[i],a+(.06 if i else 0),b-.06)
    # fachada
    z=G+(piso-2)*FH; a0,a1=z+.62,z+2.50
    box(0,W,-.10,.06,z-.12,a0,'blanco'); box(0,W,-.10,.06,a1,z+FH-.12,'blanco')
    box(-.01,W+.01,-.135,-.09,z+2.58,z+2.80,'banda')
    for x0,x1 in((0,.22),(4.05,4.42),(6.80,W)): box(x0,x1,-.10,.06,a0,a1,'blanco')
    for x0,x1,nv in((.22,4.05,4),(4.42,6.80,3)):
        if x0<1: box(x0,x1,-.035,-.02,a0,a1,'vidrio')
        else:
            q=(x1-x0)/3; box(x0,x0+q,-.035,-.02,a0,a1,'vidrio'); box(x0+2*q,x1,-.035,-.02,a0,a1,'vidrio'); box(x0+q,x0+2*q,-.035,-.02,a0,a0+.42,'vidrio'); box(x0+q,x0+2*q,-.035,-.02,a1-.42,a1,'vidrio')
        for i in range(nv+1): x=x0+(x1-x0)*i/nv; box(x-.022,x+.022,-.075,-.01,a0,a1,'alum')
        for h in(a0,a0+.42,a1-.42,a1): box(x0,x1,-.078,-.008,h-.022,h+.022,'alum')
    # cuarto trasero del lado derecho (oscuro)
    box(PX+.12,W,2.6,2.65,z+.1,z+FH-.12,'crema')
    if NOCHE: luz(5.7,1.3,z+FH-.3,1,1,22,(1,.80,.56))
box(-.01,W+.01,-.14,.0,G-.13,G+.10,'banda')
box(W-.02,W,0,D,G,TOP,'ladrillo')
# planta baja: costado de ladrillo y frente
box(0,.12,.75,D,0,G-.12,'ladrillo'); box(.12,W,D-.12,D,0,G-.12,'ladrillo'); box(W-.12,W,.75,D,0,G-.12,'ladrillo')
for y in(.9,5,9.2,13.2,D-.18): box(-.03,.14,y-.14,y+.14,0,G-.12,'cemento')
box(0,.45,.70,.9,0,G-.12,'blanco'); box(3.75,4.65,.70,.9,0,G-.12,'blanco'); box(5.75,W,.70,.9,0,G-.12,'blanco'); box(.45,3.75,.70,.9,2.55,G-.12,'negro'); box(4.65,5.75,.70,.9,2.75,G-.12,'blanco')
box(.45,3.75,.86,.88,0,2.55,'vidrio'); 
for i in range(5): x=.45+3.3*i/4; box(x-.03,x+.03,.80,.88,0,2.55,'alum')
box(.45,3.75,.80,.88,1.0,1.05,'alum')
box(4.72,5.68,.80,.86,.12,2.68,'puerta',.01)
for h0,h1 in((.35,1.15),(1.35,2.35)):
    for x0 in(4.84,5.26): box(x0,x0+.30,.775,.81,h0,h1,'puerta',.02)
cyl(5.58,.76,1.18,1.32,.022,'alum'); box(4.6,5.8,.35,.85,0,.12,'cemento',.01)
texto('INGRESO',ejes(5.2,.69,3.0,*CARA_Y),.26,'letazul'); luz(5.2,.35,G-.2,.8,.4,30 if NOCHE else 6,(1,.85,.62)); luz(2.1,2.2,G-.3,2.5,1.5,60 if NOCHE else 12,(1,.86,.66))
# azotea: parapeto, alero y tanque
box(0,W,-.10,.08,TOP-.02,TOP+.95,'blanco'); box(0,.12,.08,D,TOP+.1,TOP+.62,'ladrillo'); box(W-.12,W,.08,D,TOP+.1,TOP+.62,'ladrillo'); box(0,W,D-.12,D,TOP+.1,TOP+.62,'ladrillo')
box(.12,W-.12,.08,D-.12,TOP+.10,TOP+.12,'cemento'); box(-.02,.14,.0,D,TOP+.62,TOP+.67,'cemento'); box(-.01,W+.01,-.135,-.09,TOP-.17,TOP-.02,'banda')
for x in(.5,6.5):
    for y in(.5,3.6): box(x-.12,x+.12,y-.12,y+.12,TOP+.1,TOP+1.6,'marron')
box(-.05,W+.05,-1.05,4.0,TOP+1.6,TOP+1.76,'techo'); box(-.06,W+.06,-1.12,-1.03,TOP+1.58,TOP+1.94,'blanco'); 
cyl(4.9,11.2,TOP+.12,TOP+.5,1.0,'cemento'); cyl(4.9,11.2,TOP+.5,TOP+1.75,.78,'negro'); cyl(4.9,11.2,TOP+1.75,TOP+2.05,.78,'negro',.28); 
for h in(.8,1.1,1.4): cyl(4.9,11.2,TOP+h,TOP+h+.05,.80,'negro')
planta(1.0,6.0,TOP+.12,1.3); planta(1.0,8.2,TOP+.12,1.1)
box(1.6,2.7,6.6,7.0,TOP+.45,TOP+.50,'mueble',.01); box(1.6,2.7,7.0,7.05,TOP+.5,TOP+.95,'mueble',.01)
for x in(1.7,2.6): box(x-.03,x+.03,6.63,6.97,TOP+.12,TOP+.45,'negro')
# letrero vertical
sz0,sz1=G+2.35,G+7.35; sy0,sy1=-1.42,-.28; sx=4.18
box(sx-.11,sx+.11,sy0,sy1,sz0,sz1,'letblanco',.01); box(sx-.125,sx+.125,sy0-.03,sy1+.03,sz0-.03,sz0+.78,'letazul',.01)
for z in(sz0,sz1): box(sx-.13,sx+.13,sy0-.04,sy1+.04,z-.03,z+.03,'negro')
for y in(sy0,sy1): box(sx-.13,sx+.13,y-.04 if y==sy0 else y,y if y==sy0 else y+.04,sz0,sz1,'negro')
for z in(sz0+.6,sz1-.5): box(sx-.03,sx+.03,sy1,-.08,z-.03,z+.03,'negro')
ym=(sy0+sy1)/2
for i,ch in enumerate('HOSTAL'): texto(ch,ejes(sx-.118,ym,sz1-.42-i*.70,*CARA_X),1.06,'letazul')
texto('ANITA',ejes(sx-.133,ym,sz0+.36,*CARA_X),.44,'letclaro')
# terreno
box(-1.5,W+1.5,-1.9,D+.6,-.16,0,'vereda',.02); box(-1.5,W+1.5,-2.05,-1.9,-.20,-.0,'borde',.02); box(-1.5,W+1.5,-4.6,-2.05,-.34,-.16,'asfalto')
box(-1.55,W+1.55,-4.65,D+.65,-.75,-.30,'base',.03)
for i in range(4): box(-1.1+i*2.5,.2+i*2.5,-3.5,-3.38,-.16,-.155,'letblanco' if not NOCHE else 'toalla')
planta(6.35,.25,0,1.25); planta(4.2,.25,0,1.1)
# farol
cyl(7.9,-1.5,0,4.6,.05,'negro',.04); box(7.0,7.95,-1.54,-1.46,4.55,4.62,'negro',.01); box(6.95,7.4,-1.60,-1.40,4.47,4.55,'lamp' if NOCHE else 'melam',.01)
if NOCHE:
    k=luz(3.4,-7,2.2,6,2,420,(1,.80,.60)); k.rotation_euler=(math.radians(118),0,0)
    luz(7.1,-1.5,4.4,.5,.3,260,(1,.72,.42))

# ---------- luz y cámara ----------
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); r=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs['Z'],r.inputs[0])
e=r.color_ramp.elements
if NOCHE: e[0].color=(.10,.085,.12,1); e[1].color=(.010,.020,.065,1); x=e.new(.25); x.color=(.035,.05,.13,1)
else: e[0].color=(.80,.84,.88,1); e[1].color=(.10,.26,.70,1); x=e.new(.30); x.color=(.36,.58,.92,1)
nt.links.new(r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.0 if not NOCHE else 1.1
sun=bpy.data.lights.new('sun','SUN'); sun.energy=4.4 if not NOCHE else .22; sun.angle=.02 if not NOCHE else .1; sun.color=(1,.94,.84) if not NOCHE else (.55,.68,1)
so=bpy.data.objects.new('sun',sun); C.objects.link(so); so.rotation_euler=Vector((-.52,-.95,1.25)).to_track_quat('Z','Y').to_euler()
cam=bpy.data.cameras.new('cam'); co=bpy.data.objects.new('cam',cam); C.objects.link(co); S.camera=co
th=math.radians(43); dist=62; tgt=Vector((2.95,6.0,7.35)); co.location=tgt+Vector((-math.cos(th)*dist,-math.sin(th)*dist,15.5)); co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler(); cam.lens=97; cam.sensor_width=36
RH=int(RW*1.0)
S.render.resolution_x=RW; S.render.resolution_y=RH; S.render.resolution_percentage=100; S.render.film_transparent=True
S.render.engine='CYCLES'; cy=S.cycles; cy.device='CPU'; cy.samples=SPP; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.015; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=7; cy.diffuse_bounces=4; cy.glossy_bounces=4; cy.transparent_max_bounces=8; cy.sample_clamp_indirect=6; cy.caustics_reflective=False; cy.caustics_refractive=False
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.42 if not NOCHE else .75
S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.filepath=OUT
bpy.context.view_layer.update()
def pr(p): v=w2c(S,co,Vector(p)); return [round(v.x*1000,1),round((1-v.y)*1000*RH/RW,1)]
luces=[pr((W*i/16,-1.15,TOP+1.55-.10*math.sin(math.pi*(i%4)/4))) for i in range(17)]+[pr((-.02,D*i/26,TOP+.60-.13*math.sin(math.pi*(i%4)/4))) for i in range(1,27)]
for p in range(3): z=G+(p+1)*FH-.02; luces+=[pr((-.03,D*i/22,z-.14-.10*math.sin(math.pi*(i%4)/4))) for i in range(1,23)]
json.dump({'vb':[1000,round(1000*RH/RW)],'cuartos':{k:[pr(q) for q in v] for k,v in HOT.items()},'luces':luces,'letrero':pr((sx,ym,sz0))},open(OUT.replace('.png','.json'),'w'))
if SPP: bpy.ops.render.render(write_still=True)
