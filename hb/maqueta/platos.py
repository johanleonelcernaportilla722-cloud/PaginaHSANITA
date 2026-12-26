import cv2,numpy as np,glob,os
T='/tmp/claude-tool-results/e7dd1441-d3fb-5f5e-917f-abd4b20a9795/mcp-remote-browser-blob-'
def f(k): return sorted(glob.glob(T+'*'+k+'*'))[-1]
DEF={
'tamal':(f('ouharu'),[[(222,208),(430,218),(560,215),(605,180),(620,230),(740,235),(768,245),(778,300),(770,430),(750,465),(600,470),(235,475),(222,400)],[(200,530),(240,515),(420,510),(560,500),(750,483),(760,560),(757,740),(620,725),(500,705),(490,740),(430,772),(415,725),(270,720),(205,700),(193,620)]],22),
'chicharron':(f('kj3j3y'),[[(185,370),(205,330),(270,310),(335,295),(420,290),(425,255),(445,270),(480,270),(585,272),(600,300),(620,295),(740,277),(770,290),(862,490),(850,530),(800,580),(700,600),(640,612),(570,580),(540,550),(530,600),(490,650),(470,700),(430,688),(330,660),(275,620),(270,590),(190,585),(150,540),(145,470),(165,430),(215,425),(195,395)]],0),
'tacutacu':(f('c0ddxn'),[[(20,385),(75,380),(90,425),(130,420),(160,435),(120,400),(150,330),(270,300),(280,240),(320,180),(390,155),(460,160),(520,200),(530,240),(600,200),(660,215),(720,215),(760,205),(840,205),(900,260),(890,310),(905,370),(940,400),(940,480),(975,560),(975,640),(900,690),(830,705),(700,700),(480,740),(350,755),(230,755),(130,700),(70,640),(80,580),(20,565)]],26),
'ceviche':(f('6bigdh'),[[(320,360),(380,340),(390,285),(480,270),(560,280),(580,325),(625,338),(700,375),(745,420),(755,500),(740,590),(720,650),(660,690),(600,715),(490,725),(480,680),(430,712),(395,700),(320,620),(265,622),(285,560),(260,510),(290,460),(330,430),(370,385),(325,385)]],24),
'carapulcra':(f('y4m35u'),[[(225,340),(260,345),(300,300),(370,260),(480,262),(480,245),(550,270),(620,285),(695,310),(690,350),(730,400),(725,470),(690,510),(715,560),(660,590),(600,620),(595,670),(570,715),(520,705),(430,740),(380,715),(310,720),(260,680),(240,600),(220,535),(245,500),(245,420),(255,375)]],24),
'arrozpato':(f('3tc235'),[[(131,440),(150,330),(200,300),(270,245),(370,200),(420,175),(530,148),(600,155),(680,200),(790,270),(830,340),(838,420),(855,500),(865,600),(850,680),(770,760),(620,805),(560,790),(470,825),(390,790),(365,710),(290,790),(245,785),(310,730),(265,690),(220,680),(165,610),(131,590)]],24),
'alfajores':(f('082sp6'),[[(150,280),(240,232),(350,225),(470,270),(490,330),(500,290),(580,225),(690,208),(825,270),(835,360),(800,420),(905,465),(970,580),(940,690),(860,760),(760,775),(680,765),(600,680),(592,770),(570,795),(530,780),(445,785),(420,725),(360,745),(330,790),(240,810),(175,790),(120,750),(65,620),(80,540),(180,465),(165,400),(150,350)]],16),
'salchicha':(None,None,20),
}
sal=max(glob.glob(T+'*'),key=os.path.getmtime); im=cv2.imread(sal); print('salchicha',im.shape); g=np.where(im.max(2)>40); print(g[0].min(),g[0].max(),g[1].min(),g[1].max())
P0=[(45,150),(60,95),(110,50),(180,32),(230,30),(215,5),(260,5),(330,30),(385,70),(418,130),(415,190),(380,240),(300,275),(210,285),(120,270),(65,225)]
h,w=im.shape[:2]; pg=cv2.imread('/tmp/wm/raw/comida/Salchicha huachana.jpg')
# posición exacta de la foto dentro de la captura
best=None
for s in np.arange(1.0,2.05,.01):
    t=cv2.resize(pg,None,fx=s,fy=s)
    if t.shape[1]>w or t.shape[0]>h: break
    r=cv2.minMaxLoc(cv2.matchTemplate(im[::2,::2],t[::2,::2],cv2.TM_CCOEFF_NORMED)); 
    if best is None or r[1]>best[0]: best=(r[1],s,r[3][0]*2,r[3][1]*2)
print(best); _,s,ox,oy=best; DEF['salchicha']=(sal,[[(int(x*s+ox),int(y*s+oy)) for x,y in P0]],20)
os.makedirs('/tmp/cut',exist_ok=True); prev=[]
def realza(b,k):
    b=b.astype(np.float32); m=b.reshape(-1,3)
    hsv=cv2.cvtColor(np.clip(b,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV).astype(np.float32); hsv[...,1]*=1.10; hsv[...,2]=np.clip(hsv[...,2]*k,0,255); b=cv2.cvtColor(np.clip(hsv,0,255).astype(np.uint8),cv2.COLOR_HSV2BGR).astype(np.float32); b*=np.array([.95,1.0,1.04]); bl=cv2.GaussianBlur(b,(0,0),1.6); return np.clip(b+.45*(b-bl),0,255).astype(np.uint8)
for n,(fi,pols,er) in DEF.items():
    im=cv2.imread(fi); m=np.zeros(im.shape[:2],np.uint8); cv2.fillPoly(m,[np.array(p) for p in pols],1); out=cv2.dilate(m,np.ones((9,9)))
    gc=np.where(out>0,cv2.GC_PR_BGD,cv2.GC_BGD).astype(np.uint8); gc[m>0]=cv2.GC_PR_FGD
    if er: gc[cv2.erode(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(er*2+1,er*2+1)))>0]=cv2.GC_FGD
    cv2.grabCut(im,gc,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK); a=((gc==1)|(gc==3)).astype(np.uint8)
    a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((3,3))); nn,l,st,_=cv2.connectedComponentsWithStats(a); a=np.isin(l,[i for i in range(1,nn) if st[i,4]>350]).astype(np.uint8); inv,l,st,_=cv2.connectedComponentsWithStats(1-a); 
    for i in range(1,inv):
        if st[i,4]<500: a[l==i]=1
    al=cv2.GaussianBlur(cv2.erode(a,np.ones((3,3))).astype(np.float32),(0,0),1.3); ys,xs=np.where(a>0); c,r=cv2.minEnclosingCircle(np.c_[xs,ys].astype(np.float32)); R=int(r)+4; q=np.zeros((2*R,2*R,4),np.uint8); x0,y0=int(c[0])-R,int(c[1])-R
    Y,X=np.mgrid[0:2*R,0:2*R]; sx,sy=X+x0,Y+y0; ok=(sx>=0)&(sy>=0)&(sx<im.shape[1])&(sy<im.shape[0]); col=realza(im,1.08); q[...,:3][ok]=col[sy[ok],sx[ok]]; q[...,3][ok]=(al[sy[ok],sx[ok]]*255).astype(np.uint8); cv2.imwrite(f'/tmp/cut/{n}.png',q); print(n,R)
# bandeja de pisco sour
im=cv2.imread(f('7crsh9')).astype(np.float32); im*=np.array([.97,1.0,1.05]); im=np.clip(im,0,255).astype(np.uint8); cx,cy,rx,ry=503,494,466,390; N=780; Y,X=np.mgrid[0:N,0:N].astype(np.float32); u,v=(X/N*2-1),(Y/N*2-1); q=cv2.remap(realza(im,1.05),cx+u*rx,cy+v*ry,cv2.INTER_LANCZOS4); al=np.clip((1-np.hypot(u,v))*N/2/1.6,0,1); cv2.imwrite('/tmp/cut/pisco.png',np.dstack([q,(al*255).astype(np.uint8)]))

# salida para la web: endereza la perspectiva y centra cada plato en un cuadrado
O='/home/claude/web/hb/public/img/comida/'; os.makedirs(O,exist_ok=True)
for n,k in dict(tamal=1.0,chicharron=1.3,salchicha=1.2,tacutacu=1.22,ceviche=1.0,carapulcra=1.0,arrozpato=1.0,alfajores=1.15,pisco=1.0).items():
    q=cv2.imread(f'/tmp/cut/{n}.png',cv2.IMREAD_UNCHANGED).astype(np.float32); q[...,:3]*=q[...,3:]/255; q=cv2.resize(q,None,fx=1,fy=k,interpolation=cv2.INTER_CUBIC); q=np.clip(q,0,255)
    ys,xs=np.where(q[...,3]>60); c,r=cv2.minEnclosingCircle(np.ascontiguousarray(np.c_[xs,ys].astype(np.float32)[::7])); N=520; e=(N/2-3)/r; M=np.float32([[e,0,N/2-c[0]*e],[0,e,N/2-c[1]*e]]); q=cv2.warpAffine(q,M,(N,N),flags=cv2.INTER_AREA if e<1 else cv2.INTER_CUBIC); q=np.clip(q,0,255); a=q[...,3:]; q[...,:3]=np.clip(np.where(a>0,q[...,:3]*255/np.maximum(a,1),0),0,255); cv2.imwrite(O+n+'.webp',q.astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86]); print(n,round(e,2),os.path.getsize(O+n+'.webp'))
