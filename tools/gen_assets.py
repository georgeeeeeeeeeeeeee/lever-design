import numpy as np, cv2
rng=np.random.default_rng(7)
import os
out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','ui')+os.sep   # lever-design/assets/ui
def hexc(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in (0,2,4)],np.float32)

# --- brushed aluminium plate, 2x of 736x480
W,H=1472,960
n=rng.normal(0,1,(H,W)).astype(np.float32)
n=cv2.GaussianBlur(n,(0,0),sigmaX=90,sigmaY=0.6)
n/=n.std()
fine=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),sigmaX=14,sigmaY=0.4); fine/=fine.std()
y=np.linspace(0,1,H)[:,None]; x=np.linspace(0,1,W)[None,:]
top,bot=hexc('#e4e3de'),hexc('#c3c2bc')
base=top*(1-y[...,None])+bot*y[...,None]
band=np.exp(-((x-0.30)**2)/(2*0.10**2))*7+np.exp(-((x-0.78)**2)/(2*0.06**2))*3
lum=n*2.2+fine*3.2+band
img=base+lum[...,None]
cv2.imwrite(out+'plate-alu@2x.png',cv2.cvtColor(np.clip(img,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR))

# --- walnut cheek 44x960
w,h=44,960
yy=np.arange(h)[:,None].astype(np.float32); xx=np.arange(w)[None,:].astype(np.float32)
warp=cv2.GaussianBlur(rng.normal(0,1,(h,1)).astype(np.float32),(0,0),sigmaX=0.1,sigmaY=60)[:,0:1]*22
g=0.6*np.sin((xx+warp)*0.42)+0.35*np.sin((xx*1.9+warp*1.3)*0.8)+0.25*np.sin(xx*3.7+warp*0.6)
g+=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype(np.float32),(0,0),sigmaX=0.5,sigmaY=18)*1.1
t=(g-g.min())/(g.max()-g.min())
c1,c2,c3=hexc('#3a2316'),hexc('#5e3a23'),hexc('#7d5033')
col=np.where(t[...,None]<0.5,c1+(c2-c1)*(t[...,None]*2),c2+(c3-c2)*((t[...,None]-0.5)*2))
edge=1-0.35*(1-np.sin(np.pi*(xx+0.5)/w))  # rounded edge darker
col*=edge[...,None]; col[:, :2]*=0.8
lit=np.clip(1+0.12*(1-yy/h),0,2); col*=lit[...,None]
cv2.imwrite(out+'walnut-left@2x.png',cv2.cvtColor(np.clip(col,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR))
cv2.imwrite(out+'walnut-right@2x.png',cv2.cvtColor(np.clip(col[:,::-1],0,255).astype(np.uint8),cv2.COLOR_RGB2BGR))

# --- machined knobs (static body; pointer drawn in code)
def knob(D,name):
    S=3; M=int(D*0.2); N=(D+2*M)*S; R=D/2*S; c=N/2
    Y,X=np.mgrid[0:N,0:N].astype(np.float32); dx=X-c; dy=Y-c; r=np.hypot(dx,dy); th=np.arctan2(dy,dx)
    rr=r/R
    rgba=np.zeros((N,N,4),np.float32)
    # shadow
    sh=np.zeros((N,N),np.float32); cv2.circle(sh,(int(c),int(c+0.06*R)),int(R*0.98),1.0,-1)
    sh=cv2.GaussianBlur(sh,(0,0),R*0.09)*0.55
    # skirt (side wall) 0.84..1.0, lit from top-left
    lx,ly=-0.6,-0.8
    nx,ny=dx/np.maximum(r,1),dy/np.maximum(r,1)
    side=np.clip(-(nx*lx+ny*ly),-1,1)
    skirt=150+70*(-side)  # top-left bright
    skirt+= 6*np.sin(th*180)*0  # smooth, no knurl
    # top face, spun finish
    spin=205+20*np.cos(2*(th-np.arctan2(ly,lx)))  # bowtie highlight
    ringn=np.interp(rr,np.linspace(0,1,700),rng.normal(0,1,700)).astype(np.float32)
    spin+=ringn*3.5 + 8*(1-rr)
    face=rr<0.84
    v=np.where(face,spin,skirt)
    # chamfer ring between face and skirt
    ch=np.abs(rr-0.84)<0.025
    v=np.where(ch,180+55*(-side),v)
    # outer edge darken
    v=np.where(rr>0.97,v*0.75,v)
    col=np.stack([v*1.0,v*0.995,v*0.975],-1)
    a=np.clip((R-r)/S+0.5,0,1)
    rgba[...,:3]=col*a[...,None]
    rgba[...,3]=a+sh*(1-a)
    rgba[...,:3]=np.where(a[...,None]>0,col,0)
    # premultiply-safe composite: store straight alpha
    img=cv2.resize(rgba,(N//S,N//S),interpolation=cv2.INTER_AREA)
    alpha=img[...,3:4]; colr=img[...,:3]/np.maximum(alpha,1e-4)
    # shadow pixels are black
    out_img=np.concatenate([np.clip(colr,0,255),np.clip(alpha*255,0,255)],-1).astype(np.uint8)
    cv2.imwrite(out+name,cv2.cvtColor(out_img,cv2.COLOR_RGBA2BGRA))
    return D+2*M
for D,nm in ((144,'knob-72'),(112,'knob-56'),(88,'knob-44')):
    print(nm,knob(D,nm+'@2x.png'))
