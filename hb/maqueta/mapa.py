# Mapa 3D ilustrado de la provincia de Barranca. uso: python3 mapa.py dia|noche ancho muestras salida
import bpy, math, sys, json, random, re
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
MODO,RW,SPP,OUT=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; NOCHE=MODO=='noche'
random.seed(7); rng=np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; C=S.collection
src=open('/home/claude/web/hb/src/data/lugares.ts').read()
LUG={i:(float(x),float(y)) for i,x,y in re.findall(r'id: "(\w+)".*?x: ([\d.]+), y: ([\d.]+)',src)}
HOS=(306,468)
# ---------- trazos (en unidades del mapa) ----------
def bez(p,n=60):
    out=[p[0]]
    for i in range(0,len(p)-1,3):
        a,b,c,d=[np.array(q,float) for q in p[i:i+4]]
        for t in np.linspace(0,1,n+1)[1:]: out.append(tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d))
    return np.array(out)
COSTA=np.vstack([[(470,-500),(410,-200)],bez([(372,0),(346,150),(300,330),(262,420),(236,490),(236,560),(196,630),(160,690),(150,760),(116,830),(92,880),(70,940),(52,1000)]),[(-40,1250),(-160,1600)]])
PAN=np.vstack([[(560,-500),(480,-200)],bez([(440,0),(410,160),(372,330),(336,430),(310,500),(300,580),(262,650),(226,716),(206,800),(168,880),(150,920),(136,960),(124,1000)]),[(20,1250),(-90,1600)]])
RF=np.vstack([[(1500,60)],bez([(900,150),(760,160),(640,200),(520,190),(450,186),(400,200),(330,214)])]); RP=np.vstack([[(1500,300)],bez([(900,320),(760,300),(620,360),(480,350),(400,345),(340,360),(276,378)])]); RS=np.vstack([[(1500,520)],bez([(900,640),(780,700),(680,700),(600,690),(480,676),(380,650),(190,632)])])
def denso(P,paso=4):
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; u=np.arange(0,s[-1],paso); return np.c_[np.interp(u,s,P[:,0]),np.interp(u,s,P[:,1])]
def ondula(P,a,f,seed):
    P=denso(P); t=np.gradient(P,axis=0); t/=np.hypot(*t.T)[:,None]; n=np.c_[-t[:,1],t[:,0]]; u=np.arange(len(P))*4
    return P+n*(a*np.sin(u/f+seed)+a*.5*np.sin(u/(f*.43)+seed*2))[:,None]
RF,RP,RS=ondula(RF,5,34,1),ondula(RP,6,40,2),ondula(RS,5,36,3); PAN=denso(PAN); COSTA=denso(COSTA)
CS=denso(np.vstack([bez([(266,642),(300,628),(340,628),(400,640),(470,655),(540,664),(585,664),(606,662),(628,684),(632,700)])]),4)     # a Caral
CF=denso(bez([(398,218),(440,214),(470,216),(520,212),(590,212),(640,214),(690,208),(740,200),(820,178),(900,172)]),4)  # a Huaraz
CB=denso(bez([(572,212),(560,180),(575,140),(586,112)]),4)
def dist(X,Y,P,signo=False,paso=3):
    P=P[::paso]; best=np.full(X.shape,1e9); sg=np.zeros(X.shape)
    for a,b in zip(P[:-1],P[1:]):
        d=b-a; L=d@d; t=np.clip(((X-a[0])*d[0]+(Y-a[1])*d[1])/L,0,1); px,py=X-(a[0]+t*d[0]),Y-(a[1]+t*d[1]); q=px*px+py*py; m=q<best; best[m]=q[m]
        if signo: sg[m]=np.sign(d[0]*(Y-a[1])-d[1]*(X-a[0]))[m]
    r=np.sqrt(best); return -r*sg if signo else r
def noise(X,Y,f,seed):
    r=np.random.default_rng(seed); G=r.random((256,256)); x,y=X*f+97.3,Y*f+41.7; i,j=np.floor(x).astype(int),np.floor(y).astype(int); u,v=x-i,y-j; u=u*u*u*(u*(u*6-15)+10); v=v*v*v*(v*(v*6-15)+10); g=lambda a,b:G[a%256,b%256]
    return (g(i,j)*(1-u)+g(i+1,j)*u)*(1-v)+(g(i,j+1)*(1-u)+g(i+1,j+1)*u)*v
def fbm(X,Y,f,o,seed,ridge=False):
    s=np.zeros(X.shape);a=1;t=0
    for k in range(o):
        n=noise(X,Y,f*2**k,seed+k); n=1-abs(2*n-1) if ridge else n; s+=a*n*(n if ridge else 1); t+=a; a*=.5
    return s/t
sm=lambda e0,e1,x:(lambda t:t*t*(3-2*t))(np.clip((x-e0)/(e1-e0),0,1))
PUEB={'paramonga':(425,182,30,120),'pativilca':(405,322,24,90),'barranca':(292,470,54,420),'supe':(300,642,25,95),'puerto':(236,628,20,70)}
def campo(X,Y):
    dc=dist(X,Y,COSTA,True)+ (fbm(X,Y,.022,3,5)-.5)*20
    dr=np.minimum(np.minimum(dist(X,Y,RF),dist(X,Y,RP)),dist(X,Y,RS)); dv=np.minimum(dist(X,Y,PAN),np.minimum(dist(X,Y,CS),np.minimum(dist(X,Y,CF),dist(X,Y,CB))))
    pueb=np.zeros(X.shape)
    for x,y,r,_ in PUEB.values(): pueb=np.maximum(pueb,1-sm(r*1.0,r*1.9,np.hypot(X-x,Y-y)))
    lug=np.zeros(X.shape)
    for k,(x,y) in LUG.items(): lug=np.maximum(lug,1-sm(24,78,np.hypot(X-x,(Y-y-10)*.9)))
    llano=1-sm(150,300,dc+ (fbm(X,Y,.012,3,9)-.5)*110); llano*=sm(300,350,Y)*(1-sm(585,640,Y)) # campiña Barranca-Pativilca
    m=sm(18,190,dc)*sm(30,115,dr+(fbm(X,Y,.02,3,21)-.5)*46)*(1-.92*llano)*(1-pueb)*(1-lug)*sm(9,46,dv)
    alt=.72*fbm(X,Y,.0078,6,31,True)+.28*fbm(X,Y,.011,3,61); h=.05+.0004*np.clip(dc,0,900)+m*(.16+.84*alt**1.2)*(.92+.0013*np.clip(dc,0,900))+ (fbm(X,Y,.06,3,50)-.5)*.02*(1-pueb)
    q=np.hypot(X-LUG['cristo'][0]-14,Y-LUG['cristo'][1]); h+=.34*np.exp(-(q/19)**2)                   # cerro del Cristo
    q=np.hypot(X-LUG['laisla'][0]+6,Y-LUG['laisla'][1]); isla=np.exp(-(q/8.5)**2)
    tierra=sm(-1.5,3,dc); H=np.where(dc>0,h*sm(-2,14,dc)+.004,-.03-.002*np.clip(-dc,0,60)); H=np.maximum(H,.20*isla-.03)
    return dc,dr,dv,pueb,llano,m,alt,H,isla
def alto(x,y): return float(campo(np.array([[float(x)]]),np.array([[float(y)]]))[7][0,0])
def W(x,y,z=0): return ((x-450)/100,-(y-450)/100,z)

# ---------- materiales ----------
def mat(name,col,rough=.7,emit=None,es=0,spec=.35,coat=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec; b.inputs['Coat Weight'].default_value=coat
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=es
    return m
def vcol(name,rough,bump=None,spec=.3):
    m=mat(name,(1,1,1),rough,spec=spec); nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'; nt.links.new(a.outputs[0],b.inputs['Base Color'])
    if bump:
        g=nt.nodes.new('ShaderNodeNewGeometry'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=bump[2]; n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=bump[0]; n.inputs['Detail'].default_value=5; p=nt.nodes.new('ShaderNodeBump'); p.inputs['Strength'].default_value=bump[1]; p.inputs['Distance'].default_value=.02
        nt.links.new(g.outputs['Position'],mp.inputs[0]); nt.links.new(mp.outputs[0],n.inputs['Vector']); nt.links.new(n.outputs[0],p.inputs['Height']); nt.links.new(p.outputs[0],b.inputs['Normal'])
    return m
M=dict(tierra=vcol('tierra',.95,(16,.45,(1,1,1)),.1),mar=vcol('mar',.16,(8,.75,(.8,1.6,1)),.5),asf=mat('asf',(.035,.035,.038),.85),lin=mat('lin',(.85,.62,.18),.6,(1,.75,.3),1.2 if NOCHE else 0),afirm=mat('afirm',(.50,.36,.21),.95),rio=mat('rio',(.05,.23,.30),.10,spec=.6),
 adobe=mat('adobe',(.50,.31,.15),.95),adobe2=mat('adobe2',(.60,.41,.22),.95),piedra=mat('piedra',(.33,.27,.21),.9),blanco=mat('blanco',(.82,.82,.80),.5),teja=mat('teja',(.42,.11,.055),.7),azul=mat('azul',(.02,.10,.55),.15,(1,.72,.38),2.6 if NOCHE else 0,coat=.4),negro=mat('negro',(.03,.03,.035),.4),
 casas=vcol('casas',.8),vent=mat('vent',(.9,.7,.4),.5,(1,.58,.20),7),arbol=mat('arbol',(.030,.105,.022),.9),arbol2=mat('arbol2',(.060,.155,.030),.9),madera=mat('madera',(.16,.07,.03),.7),rojo=mat('rojo',(.55,.05,.03),.6),amar=mat('amar',(.80,.48,.08),.6),turq=mat('turq',(.04,.38,.42),.6),crema=mat('crema',(.72,.60,.40),.8),dorado=mat('dorado',(.80,.50,.12),.35,(1,.75,.3),3 if NOCHE else .15))
def malla(v,f,m,smooth=False,col=None):
    me=bpy.data.meshes.new('m'); me.from_pydata([tuple(q) for q in v],[],[tuple(int(i) for i in q) for q in f]); 
    if smooth: me.shade_smooth()
    o=bpy.data.objects.new('m',me); C.objects.link(o); me.materials.append(M[m])
    if col is not None: a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[col,np.ones(len(col))].astype(np.float32).ravel())
    return o
def rejilla(x0,x1,y0,y1,nx,ny,H,col,m):
    X,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny)); v=np.c_[((X-450)/100).ravel(),(-(Y-450)/100).ravel(),H.ravel()].astype(np.float32); i=np.arange(nx*ny).reshape(ny,nx); f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
    me=bpy.data.meshes.new('g'); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype=np.int32)); me.polygons.foreach_set('loop_total',np.full(len(f),4,np.int32)); me.update(); me.validate(); me.shade_smooth()
    a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[col.reshape(-1,3),np.ones(len(v))].astype(np.float32).ravel()); o=bpy.data.objects.new('g',me); C.objects.link(o); me.materials.append(M[m]); return o
mix=lambda a,b,t:np.asarray(a)*(1-t[...,None])+np.asarray(b)*t[...,None]
# ---------- terreno ----------
x0,x1,y0,y1=-260,1160,-420,1060; nx,ny=1000,1040
X,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny)); dc,dr,dv,pueb,llano,m,alt,H,isla=campo(X,Y)
gy,gx=np.gradient(H*100,(y1-y0)/ny,(x1-x0)/nx); pend=np.clip(np.hypot(gx,gy)*.8,0,1)
n1=fbm(X,Y,.03,5,71); col=mix((.62,.43,.23),(.74,.56,.34),n1); col=mix(col,(.40,.235,.115),sm(.25,.9,pend)); col=mix(col,(.50,.33,.18),sm(.35,1.1,H)*.7); col=mix(col,(.80,.64,.42),(1-sm(4,26,dc)))
verde=np.maximum(1-sm(24,58,dr+(fbm(X,Y,.02,3,21)-.5)*46),llano*.96)*sm(14,30,dc)*(1-pueb*.9)*(1-sm(.10,.32,pend)); verde=sm(.25,.7,verde)
an=.35; U=(X*math.cos(an)+Y*math.sin(an)); V=(-X*math.sin(an)+Y*math.cos(an)); fila=np.floor(V/13); u2=U/(15+7*((fila*7919)%5)/5)+((fila*.618)%1)*3; cu=np.floor(u2); r=np.abs(np.sin(cu*127.1+fila*311.7)*43758.5453)%1
PAL=np.array([(.105,.235,.045),(.16,.30,.06),(.24,.36,.085),(.075,.175,.035),(.34,.38,.12),(.20,.33,.075),(.44,.36,.17)]); camp=PAL[(r*len(PAL)).astype(int)]
surco=.90+.10*np.sin(np.where(r>.5,U,V)*3.2); camp=camp*surco[...,None]; bordeo=np.minimum(np.minimum(u2-cu,1-(u2-cu))*18,np.minimum(V/13-fila,1-(V/13-fila))*13); camp=mix((.27,.25,.12),camp,sm(.3,1.1,bordeo))
col=mix(col,camp,verde); col=mix(col,(.47,.40,.33),sm(.35,.9,pueb)); col=mix(col,(.36,.24,.14),sm(.22,.5,isla)); col=mix(col,(.80,.66,.45),(1-sm(2,13,dc))*sm(-3,0,dc))
rejilla(x0,x1,y0,y1,nx,ny,H,col,'tierra')
# ---------- mar ----------
t=np.clip(-dc/230,0,1); sea=mix((.085,.36,.36),(.010,.085,.155),t**.6); sea=mix(sea,(.20,.56,.52),(1-sm(0,20,-dc)))
esp=(1-sm(1.5,7,np.abs(-dc-1)))*sm(.32,.55,fbm(X,Y,.12,3,90))+(1-sm(.8,2.8,np.abs(-dc-13-6*fbm(X,Y,.03,2,95))))*sm(.5,.62,fbm(X,Y,.05,2,97))*.8; di=np.hypot(X-LUG['laisla'][0]+6,Y-LUG['laisla'][1]); esp=np.maximum(esp,(1-sm(1,3,np.abs(di-13)))*.7)
sea=mix(sea,(.86,.90,.88),np.clip(esp,0,1)); k=(X[0]<560); rejilla(x0,X[0][k][-1],y0,y1,int(k.sum()),ny,np.zeros((ny,int(k.sum()))),sea[:,k],'mar')
# ---------- cintas: ríos y vías ----------
def cinta(P,an,dz,m,suelo=True,corte=None):
    P=denso(P,3); 
    if corte is not None: P=P[corte(P)]
    P=P[(P[:,0]>x0)&(P[:,0]<x1)&(P[:,1]>y0)&(P[:,1]<y1)]; t=np.gradient(P,axis=0); t/=np.hypot(*t.T)[:,None]; n=np.c_[-t[:,1],t[:,0]]; w=an(np.arange(len(P))/len(P)) if callable(an) else np.full(len(P),an); A,B=P+n*w[:,None]/2,P-n*w[:,None]/2
    zz=np.max([campo(Q[:,0][None],Q[:,1][None])[7][0] for Q in(A,P,B)],axis=0); k=np.ones(5)/5; zz=np.maximum(np.convolve(np.pad(zz,2,'edge'),k,'valid'),.012)+dz
    v=[W(*a,z) for a,z in zip(A,zz)]+[W(*b,z) for b,z in zip(B,zz)]; N=len(P); malla(v,[(i,i+1,N+i+1,N+i) for i in range(N-1)],m,True); return P,zz
for R in(RF,RP,RS): cinta(R,lambda u:3.2+3.5*u,.012,'rio')
for c in(CS,CB): cinta(c,3.4,.018,'afirm')
cinta(CF,4.6,.018,'asf'); PP,PZ=cinta(PAN,8.6,.026,'asf')
for i in range(0,len(PP)-3,5): cinta(np.array([PP[i],PP[i+2]]),.9,.034,'lin')
# ---------- casas y árboles ----------
CV=np.array([(a,b,c) for a in(-.5,.5) for b in(-.5,.5) for c in(0,1)]); CFA=np.array([(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3)])
vs,fs,cs,ve,fe=[],[],[],[],[]
PC=np.array([(.70,.66,.58),(.62,.50,.36),(.55,.30,.20),(.30,.50,.56),(.74,.62,.36),(.66,.66,.66),(.40,.22,.15),(.78,.74,.68)])
for nom,(cx,cy,rr,num) in PUEB.items():
    k=0;a0=-.32; g=6.6
    pts=[(cx+i*g*math.cos(a0)-j*g*math.sin(a0),cy+i*g*math.sin(a0)+j*g*math.cos(a0),i,j) for i in range(-16,17) for j in range(-16,17)]; pts.sort(key=lambda p:math.hypot(p[0]-cx,(p[1]-cy)*.8)+rng.random()*7)
    q=np.array([p[:2] for p in pts]); dcq,_,dvq,*_r=campo(q[:,0][None],q[:,1][None]); hq=_r[4][0]
    for (x,y,i,j),d,dvv,z in zip(pts,dcq[0],dvq[0],hq):
        if k>=num: break
        if d<9 or dvv<8.5 or i%4==0 or j%5==0 or math.hypot(x-HOS[0],y-HOS[1])<17 or any(math.hypot(x-a,y-b)<15 for a,b in LUG.values()): continue
        k+=1; w=(.050+.012*rng.random(),.050+.012*rng.random(),.030+.05*rng.random()**2+(.03 if nom=='barranca' else 0)); wx,wy,wz=W(x,y,z-.01); ca,sa=math.cos(-a0),math.sin(-a0); v=CV*w; v=np.c_[v[:,0]*ca-v[:,1]*sa+wx,v[:,0]*sa+v[:,1]*ca+wy,v[:,2]+wz]; b=len(vs)*8; vs.append(v); fs.append(CFA+b); cs.append(np.repeat((PC[rng.integers(len(PC))]*(.85+.3*rng.random()))[None],8,0))
        if NOCHE and rng.random()<.62:
            s=.0085; e=np.array([(0,-.5*w[1]-.002,w[2]*.55)]); ex=e[0]; X0=(ex[0]+rng.uniform(-.015,.015)); q4=np.array([(X0-s,ex[1],ex[2]-s),(X0+s,ex[1],ex[2]-s),(X0+s,ex[1],ex[2]+s),(X0-s,ex[1],ex[2]+s)]); q4=np.c_[q4[:,0]*ca-q4[:,1]*sa+wx,q4[:,0]*sa+q4[:,1]*ca+wy,q4[:,2]+wz]; fe.append(np.arange(4)+4*len(ve)); ve.append(q4)
malla(np.vstack(vs),np.vstack(fs),'casas',col=np.vstack(cs))
if NOCHE:
    for i in range(0,len(PP),13):   # postes de la Panamericana
        x,y=PP[i]; b=len(ve)*4; wx,wy,wz=W(x+6,y,PZ[i]+.05); s=.010; ve.append(np.array([(wx-s,wy,wz-s),(wx+s,wy,wz-s),(wx+s,wy,wz+s),(wx-s,wy,wz+s)])); fe.append(np.arange(4)+4*(len(ve)-1))
    malla(np.vstack(ve),np.array(fe),'vent')
ico=[(0,0,1.0)]+[(.55*math.cos(a),.55*math.sin(a),.62) for a in np.linspace(0,2*math.pi,7)[:-1]]+[(.5*math.cos(a+.5),.5*math.sin(a+.5),.18) for a in np.linspace(0,2*math.pi,7)[:-1]]; ico=np.array(ico); icf=[(0,i+1,(i+1)%6+1) for i in range(6)]+[(i+1,i+7,(i+1)%6+7) for i in range(6)]+[(i+1,(i+1)%6+7,(i+1)%6+1) for i in range(6)]
qx,qy=rng.uniform(150,1000,16000),rng.uniform(-60,900,16000); d1,_,d3,pb,_,_,_,hh,_=campo(qx[None],qy[None]); ix=np.clip(((qx-x0)/(x1-x0)*(nx-1)).astype(int),0,nx-1); iy=np.clip(((qy-y0)/(y1-y0)*(ny-1)).astype(int),0,ny-1); vr=verde[iy,ix]; bd=bordeo[iy,ix]
ok=(d1[0]>14)&(d3[0]>7)&(pb[0]<.6)&(vr>.7)&((bd<1.3)|(rng.random(16000)<.05)); ok&=np.array([all(math.hypot(x-a,y-b)>17 for a,b in list(LUG.values())+[HOS]) for x,y in zip(qx,qy)])
for mt in('arbol','arbol2'):
    V_,F_=[],[]
    for x,y,z in list(zip(qx[ok],qy[ok],hh[0][ok]))[0 if mt=='arbol' else 1::2]:
        s=rng.uniform(.020,.036); V_.append(ico*(s,s,s*1.5)+np.array(W(x,y,z-.004))); F_.append(np.array(icf)+13*(len(V_)-1))
    malla(np.vstack(V_),np.vstack(F_),mt,True)
# ---------- hitos ----------
def box(cx,cy,z,w,d,h,m,rot=0,top=1.0):
    v=[]; 
    for k,(zz,s) in enumerate(((0,1),(h,top))):
        for a,b in((-1,-1),(1,-1),(1,1),(-1,1)): p,q=a*w/2*s,b*d/2*s; v.append((cx+p*math.cos(rot)-q*math.sin(rot),cy+p*math.sin(rot)+q*math.cos(rot),z+zz))
    return malla(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def cil(cx,cy,z,r,h,m,r2=None,n=24):
    r2=r if r2 is None else r2; v=[(cx+r*math.cos(2*math.pi*i/n),cy+r*math.sin(2*math.pi*i/n),z) for i in range(n)]+[(cx+r2*math.cos(2*math.pi*i/n),cy+r2*math.sin(2*math.pi*i/n),z+h) for i in range(n)]; return malla(v,[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m)
TOPE={}
def pos(k,dx=0,dy=0): x,y=LUG[k]; return W(x+dx,y+dy,alto(x+dx,y+dy)-.012)
def piram(x,y,z,w,d,h,n,rot=0):
    for i in range(n): s=1-i*.62/n; box(x,y,z+h*i/n,w*s,d*s,h/n+.001,'adobe' if i%2 else 'adobe2',rot,.95)
    f=Vector((math.sin(rot),-math.cos(rot),0)); 
    for i in range(n*2): s=1-(i/2)*.62/n; box(x+f.x*d*.5*s*.99,y+f.y*d*.5*s*.99,z,w*.16,.03,h*(i+1)/(n*2),'crema',rot)
x,y,z=pos('caral'); piram(x,y+.02,z,.36,.30,.24,6,.1); piram(x-.34,y+.10,z,.22,.19,.14,4,-.2); piram(x+.33,y+.12,z,.24,.20,.15,4,.35); piram(x+.30,y-.16,z,.16,.14,.09,3,.1); cil(x-.02,y-.26,z,.105,.022,'crema'); cil(x-.02,y-.26,z+.004,.072,.0195,'adobe'); TOPE['caral']=.27
x,y,z=pos('fortaleza'); piram(x,y,z,.40,.34,.27,5,.25); 
for a,b in((-.21,-.17),(.21,-.17),(-.21,.17),(.21,.17)): box(x+a,y+b,z,.11,.11,.09,'adobe2',.25,.9)
TOPE['fortaleza']=.30
x,y,z=pos('cerroblanco'); piram(x,y,z,.28,.24,.17,4,-.1); box(x+.2,y-.08,z,.1,.08,.05,'adobe2'); TOPE['cerroblanco']=.20
x,y,z=pos('huaricanga'); piram(x,y+.04,z,.32,.20,.13,3,.1); box(x-.10,y-.16,z,.035,.03,.15,'piedra',.3,.7); box(x+.02,y-.18,z,.04,.03,.12,'piedra',-.2,.75); TOPE['huaricanga']=.17
x,y,z=pos('aspero'); piram(x,y,z,.22,.18,.12,4,.15); piram(x+.19,y+.05,z,.12,.11,.06,3); TOPE['aspero']=.15
def casa(x,y,z,w,d,h,m,rot=0,hr=.6):
    box(x,y,z,w,d,h,m,rot); c,s=math.cos(rot),math.sin(rot); L=[(-.56,-.58,0),(.56,-.58,0),(.56,.58,0),(-.56,.58,0),(-.56,0,1),(.56,0,1)]; malla([(x+a*w*c-b*d*s,y+a*w*s+b*d*c,z+h+e*h*hr) for a,b,e in L],[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5),(3,2,1,0)],'teja')
x,y,z=pos('brujas'); casa(x,y,z,.16,.12,.13,'crema',.2,.8); casa(x+.07,y-.03,z,.075,.075,.20,'crema',.2,.9); box(x-.03,y-.07,z+.05,.025,.006,.035,'vent' if NOCHE else 'negro',.2); TOPE['brujas']=.27
def iglesia(k):
    x,y,z=pos(k); box(x,y-.10,z,.24,.14,.008,'crema'); casa(x,y+.05,z,.10,.18,.09,'blanco',0,.45); box(x,y-.045,z,.15,.03,.12,'blanco')
    for s in(-.06,.06): box(x+s,y-.045,z,.042,.042,.17,'blanco'); cil(x+s,y-.045,z+.17,.024,.035,'teja',.003)
    box(x,y-.062,z,.03,.005,.055,'madera'); 
    for s in(-.08,.08): cil(x+s,y-.12,z,.022,.05,'arbol2',.01)
    TOPE[k]=.23
iglesia('pativilca'); iglesia('supe')
x,y,z=pos('cristo',14,0); box(x,y,z,.055,.055,.05,'piedra'); cil(x,y,z+.05,.020,.13,'blanco',.014); box(x,y,z+.135,.15,.018,.02,'blanco'); cil(x,y,z+.178,.012,.028,'blanco',.009); TOPE['cristo']=-.12
def sombr(x,y,z,m): cil(x,y,z,.002,.05,'blanco'); cil(x,y,z+.045,.028,.014,m,.002,10)
def playa(k,n,dx=6):
    a,b=LUG[k]
    for i in range(n):
        yy=b-14+28*i/max(1,n-1)
        for xx in np.arange(a-26,a+50,1.0):
            if campo(np.array([[xx]]),np.array([[yy]]))[0][0,0]>5+3*(i%2): sombr(*W(xx,yy,alto(xx,yy)-.004),['rojo','amar','turq','blanco'][i%4]); break
    TOPE[k]=.06
for k,n in(('puertochico',4),('chorrillos',7),('miraflores',7),('colorado',5)): playa(k,n)
def bote(x,y,rot,m,vela=False):
    X0,Y0,_=W(x,y); L=[(-.05,0),(-.03,.018),(.03,.018),(.055,0),(.03,-.018),(-.03,-.018)]; c,s=math.cos(rot),math.sin(rot); v=[(X0+a*.8*c-b*.6*s,Y0+a*.8*s+b*.6*c,-.004) for a,b in L]+[(X0+a*c-b*s,Y0+a*s+b*c,.018+(.008 if abs(a)>.045 else 0)) for a,b in L]; malla(v,[(5,4,3,2,1,0),(6,7,8,9,10,11)]+[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)],m)
    if vela: malla([(X0,Y0,.02),(X0,Y0,.13),(X0+.05*c,Y0+.05*s,.03)],[(0,1,2)],'blanco')
    else: box(X0-.012*c,Y0-.012*s,.018,.022,.018,.02,'blanco',rot)
    if NOCHE: box(X0,Y0,.05,.007,.007,.007,'vent')
for i,(x,y) in enumerate([(205,440),(188,452),(212,468),(182,478),(90,790),(74,812),(98,824),(60,784),(150,610),(140,592),(60,300),(150,250),(30,560)]): bote(x,y,i*1.1,['rojo','turq','amar','blanco'][i%4],i>9)
TOPE['caletavidal']=.05; TOPE['laisla']=.20
for i in range(7): a,b=LUG['caletavidal']; x,y,z=W(a+14+i%4*8,b-10+i//4*10,alto(a+14+i%4*8,b-10+i//4*10)-.01); casa(x,y,z,.055,.045,.035,['turq','crema','blanco'][i%3],.4*i,.6)
# hostal en miniatura
x,y,z=W(*HOS,alto(*HOS)-.01); box(x,y,z,.17,.24,.40,'blanco'); box(x,y,z+.40,.185,.27,.018,'crema')
for i in range(4):
    zz=z+.085+i*.078; box(x-.018,y-.121,zz,.095,.006,.050,'azul'); box(x+.055,y-.121,zz,.040,.006,.050,'azul')
    for j in range(3): box(x-.086,y-.07+j*.07,zz,.005,.042,.046,'azul')
    box(x,y-.122,zz+.058,.172,.004,.012,'negro')
box(x+.045,y-.121,z,.03,.006,.06,'rojo'); box(x+.02,y-.155,z+.16,.014,.055,.18,'negro'); box(x+.02,y-.155,z+.19,.017,.045,.14,'dorado'); cil(x,y,z-.004,.24,.012,'dorado',n=48); cil(x,y,z-.003,.205,.0125,'crema',n=48)
# ---------- luz y cámara ----------
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND'); tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); r=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs['Z'],r.inputs[0]); e=r.color_ramp.elements
if NOCHE: e[0].color=(.05,.07,.15,1); e[1].color=(.012,.028,.09,1)
else: e[0].color=(.80,.84,.88,1); e[1].color=(.16,.34,.74,1); q=e.new(.35); q.color=(.42,.62,.92,1)
nt.links.new(r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.75 if not NOCHE else 1.5
sun=bpy.data.lights.new('sun','SUN'); sun.energy=4.4 if not NOCHE else .55; sun.angle=.03; sun.color=(1,.90,.74) if not NOCHE else (.50,.64,1); so=bpy.data.objects.new('sun',sun); C.objects.link(so); so.rotation_euler=Vector((-1.0,.35,.95)).to_track_quat('Z','Y').to_euler()
if NOCHE:
    def pl(x,y,h,e,rad=.3): l=bpy.data.lights.new('p','POINT'); l.energy=e; l.color=(1,.62,.28); l.shadow_soft_size=rad; o=bpy.data.objects.new('p',l); C.objects.link(o); o.location=W(x,y,alto(x,y)+h)
    for n,(cx,cy,rr,num) in PUEB.items():
        for i in range(9 if n=='barranca' else 3): a=i*2.4; q=rr*.75*math.sqrt((i+.5)/(9 if n=='barranca' else 3)); pl(cx+q*math.cos(a),cy+q*math.sin(a),.16,.9,.08)
    for k in('caral','fortaleza','aspero','cerroblanco','huaricanga'): a,b=LUG[k]; pl(a-16,b+26,.10,.8,.05); pl(a+20,b+22,.10,.6,.05)
    pl(HOS[0]-6,HOS[1]+22,.18,2.0,.06); pl(LUG['cristo'][0]+10,LUG['cristo'][1]+10,.25,.7,.04)
cam=bpy.data.cameras.new('cam'); co=bpy.data.objects.new('cam',cam); C.objects.link(co); S.camera=co; el=math.radians(56); dist_=34; tgt=Vector(W(446,446,.1)); co.location=tgt+Vector((0,-math.cos(el)*dist_,math.sin(el)*dist_)); co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler(); cam.lens=135; cam.sensor_width=36
RH=int(RW*.9); S.render.resolution_x=RW; S.render.resolution_y=RH; S.render.engine='CYCLES'; cy=S.cycles; cy.device='CPU'; cy.samples=SPP; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.02; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=4; cy.diffuse_bounces=2; cy.glossy_bounces=2; cy.sample_clamp_indirect=4; cy.sample_clamp_direct=12; cy.caustics_reflective=False; cy.caustics_refractive=False
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.15 if not NOCHE else .62
S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGB'; S.render.filepath=OUT; bpy.context.view_layer.update()
def pr(x,y,z=None): v=w2c(S,co,Vector(W(x,y,alto(x,y) if z is None else z))); return [round(v.x*1000,1),round((1-v.y)*900,1)]
def ind(P,q): return int(np.argmin(np.hypot(P[:,0]-q[0],P[:,1]-q[1])))
def tramo(P,a,b): i,j=ind(P,a),ind(P,b); return P[i:j+1] if i<=j else P[j:i+1][::-1]
def simp(P): P=[pr(*q) for q in P]; return [p for i,p in enumerate(P) if i%4==0 or i==len(P)-1]
RUT={}
for k,q in LUG.items():
    if k=='caral': pts=[tramo(PAN,HOS,CS[0]),CS]
    elif k=='huaricanga': pts=[tramo(PAN,HOS,CF[0]),tramo(CF,CF[0],q)]
    elif k=='cerroblanco': pts=[tramo(PAN,HOS,CF[0]),tramo(CF,CF[0],CB[0]),CB]
    elif k in('puertochico','chorrillos','miraflores','cristo'): pts=[np.array([HOS,q],float)]
    else: pts=[tramo(PAN,HOS,q)]
    RUT[k]=simp(np.vstack([[HOS]]+pts+[[q]]))
linea=lambda P,a,b:[pr(*q) for q in P if a<=q[0]<=b][::6]
json.dump(dict(vb=[1000,900],hostal=pr(*HOS,alto(*HOS)+.42),lugares={k:pr(*q,(alto(*q) if k!='cristo' else alto(q[0]+14,q[1]))+TOPE[k]) for k,q in LUG.items()},rutas=RUT,rios=dict(fortaleza=linea(RF,480,900)[::-1],pativilca=linea(RP,480,900)[::-1],supe=linea(RS,330,900)[::-1]),via=[pr(*q) for q in PAN if 60<q[1]<900][::6]),open(OUT.replace('.png','.json'),'w'))
if SPP: bpy.ops.render.render(write_still=True)
