# SUPERSEDED 13 Dec 2026 for the graphite knobs, plate and rails: render/kit/export_assets.py (Blender, K33-K37) now makes
# gknob-*, plate-graphite and rail-* in assets/ui. Running this script would overwrite them with the old drawn versions.
import numpy as np, cv2, sys
rng=np.random.default_rng(11)
import os
out=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','ui')+os.sep   # lever-design/assets/ui
def hexc(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in (0,2,4)],np.float32)
def save(name,rgb): cv2.imwrite(out+name,cv2.cvtColor(np.clip(rgb,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR))

# Bead-blasted black anodised plate, 2x of 1224 x 800
W,H=2448,1600
y=np.linspace(0,1,H)[:,None,None]
base=hexc('#2c2d31')*(1-y)+hexc('#222326')*y
grain=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),0.7); grain/=grain.std()
mott=cv2.GaussianBlur(rng.normal(0,1,(H//8,W//8)).astype(np.float32),(0,0),6); mott=cv2.resize(mott/mott.std(),(W,H))
xx=np.linspace(0,1,W)[None,:]
sheen=np.exp(-((xx-0.25)**2)/(2*0.18**2))*3.0
img=base+(grain*2.2+mott*1.0+sheen)[...,None]
img*=np.array([1.0,1.0,1.04])
save('plate-graphite@2x.png',img)

# Side rail: anodised bar with a bright machined chamfer on the inner edge, 36 x 1600 (18 px wide)
w=36
rail=np.zeros((H,w,3),np.float32)
x=np.arange(w)[None,:].astype(np.float32)
prof=40+22*np.sin(np.pi*(x+0.5)/w)   # rounded bar
g2=cv2.GaussianBlur(rng.normal(0,1,(H,w)).astype(np.float32),(0,0),0.7)*2.0
v=prof+g2+12*(1-np.linspace(0,1,H)[:,None])
rail[...]=v[...,None]*np.array([0.98,1.0,1.06])
save('rail-left@2x.png',rail); 
r2=rail[:,::-1].copy(); save('rail-right@2x.png',r2)

# Knobs: black anodised skirt, spun dark face, bright machined chamfer
def knob(D,name):
    S=3; M=int(D*0.2); N=(D+2*M)*S; R=D/2*S; c=N/2
    Y,X=np.mgrid[0:N,0:N].astype(np.float32); dx=X-c; dy=Y-c; r=np.hypot(dx,dy); th=np.arctan2(dy,dx); rr=r/R
    sh=np.zeros((N,N),np.float32); cv2.circle(sh,(int(c),int(c+0.07*R)),int(R*0.98),1.0,-1); sh=cv2.GaussianBlur(sh,(0,0),R*0.1)*0.7
    lx,ly=-0.6,-0.8; nx,ny=dx/np.maximum(r,1),dy/np.maximum(r,1); side=np.clip(-(nx*lx+ny*ly),-1,1)
    skirt=46+26*(-side)
    ringn=np.interp(rr,np.linspace(0,1,700),rng.normal(0,1,700)).astype(np.float32)
    face=58+14*np.cos(2*(th-np.arctan2(ly,lx)))+ringn*2.0+4*(1-rr)
    v=np.where(rr<0.80,face,skirt)
    ch=(rr>=0.80)&(rr<0.855)
    v=np.where(ch,150+70*(-side),v)          # bright machined chamfer
    v=np.where(rr>0.97,v*0.7,v)
    col=np.stack([v,v*1.0,v*1.04],-1)
    a=np.clip((R-r)/S+0.5,0,1)
    rgba=np.zeros((N,N,4),np.float32); rgba[...,:3]=col; rgba[...,3]=a+sh*(1-a)
    rgba[...,:3]=np.where(a[...,None]>0,col,0)
    img=cv2.resize(rgba,(N//S,N//S),interpolation=cv2.INTER_AREA)
    al=img[...,3:4]; cr=img[...,:3]/np.maximum(al,1e-4)
    o=np.concatenate([np.clip(cr,0,255),np.clip(al*255,0,255)],-1).astype(np.uint8)
    cv2.imwrite(out+name,cv2.cvtColor(o,cv2.COLOR_RGBA2BGRA)); return (D+2*M)//2
for D in (72,56,44,36):
    print(D, knob(D*2,f'gknob-{D}@2x.png'))
