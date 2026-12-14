import numpy as np,cv2 as cv,glob,json,sys,multiprocessing as mp,subprocess as sp,functools
from math import *
from PIL import Image,ImageFont,ImageDraw
cv.setNumThreads(1)
from pathlib import Path
assets=Path(__file__).resolve().parents[1]/"assets"
m=cv.cvtColor(cv.imread(str(assets/"planet.jpg")),cv.COLOR_BGR2RGB);scale=m.shape[1]/360
W,H=1080,1920
y,x=np.mgrid[:384,:216].astype('float32');x=x*5-538;y=867-y*5
fade=np.minimum(1,np.maximum(0,(np.abs(np.arange(H)-855)-310)/550))[:,None,None]
shade=(254-190*fade).astype('uint8')
def sm(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
def pop(t):return sm(t/.26)*(1+.12*exp(-((t-.24)/.12)**2))
def earth(t,k,u):
 for (a,*p),(b,*q) in zip(keys,keys[1:]):
  if t<=b:break
 h=sm((t-a)/(b-a));lo,la=(radians(l+(r-l)*h) for l,r in zip(p[:2],q));R=p[2]*(q[2]/p[2])**h
 X=x/R;Y=y/R;d=1-X*X-Y*Y;Z=np.sqrt(d.clip(0))
 lon=np.degrees(np.arctan2(X,Z*cos(la)-Y*sin(la)))
 lat=np.arcsin((Y*cos(la)+Z*sin(la)).clip(-1,1))*57.29578
 def up(a):return cv.resize(a,(W,H),interpolation=cv.INTER_LINEAR)
 # align longitude across horizontal rows
 xx=up(lon)*scale+np.float32((degrees(lo)+180)*scale)
 yy=up(90-lat)*scale
 def sample(a,method):return cv.remap(a,xx,yy,method,borderMode=cv.BORDER_WRAP)
 z=sample(m,cv.INTER_LINEAR)
 if R<1300:
  D=up(d);z[D<0]=(5,14,32)
  light=up((Z*.39+.58-Y*-.12-X*.14).clip(.25,1))
  z=cv.multiply(z,cv.merge([light]*3),dtype=cv.CV_8U)
  rim=up(np.exp(-abs(d)*21)*195).astype('uint8')
  z=cv.add(z,cv.merge([rim//4,rim,rim]))
 z=cv.multiply(z,cv.resize(shade,(W,H))[:,:,None].repeat(3,axis=2),scale=1/255)
 return Image.fromarray(z)
@functools.lru_cache(400)
def font(n,b):return ImageFont.truetype(str(assets/"LiberationSans-Bold.ttf"),n)
def txt(im,s,y,n,color='white',b=True,x=531,width=900):
 if n<5:return
 f=font(n,b);w=f.getlength(s)
 if w>width:f=font(int(n*width/w),b)
 dr=ImageDraw.Draw(im);a=max(2,n//23)
 dr.text((x,y+a),s,font=f,anchor='mm',fill='#08152a',stroke_width=a+2,stroke_fill='#08152a')
 dr.text((x,y),s,font=f,anchor='mm',fill=color,stroke_width=a,stroke_fill='#08152a')
gold='#ffdb48'
mint='#74ffbf';red='#ff6854'
rng=np.random.default_rng(41);dust=rng.random((500,3))
def dot(d,x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=c)
import ast
def title(im,s,x,y,n=64,col='white'):
 f=ImageFont.truetype(str(assets/'LiberationSerif-Bold.ttf'),n)
 d=ImageDraw.Draw(im);d.text((x,y+4),s,font=f,anchor='mm',fill='black',stroke_width=5,stroke_fill='#102022')
 d.text((x,y),s,font=f,anchor='mm',fill=col,stroke_width=3,stroke_fill='#102022')
def pin(im,x,y,t):
 d=ImageDraw.Draw(im,'RGBA')
 for k in [0,.5]:
  h=(t*1.14+k)%1;r=14+64*h;d.ellipse((x-r,y-r,x+r,y+r),outline=(255,225,124,int(255*(1-h))),width=4)
 dot(d,x,y,18,'#21221e');dot(d,x,y,14,'white');dot(d,x,y,10,gold)
def caption(im,t,l):
 for a,b in reversed(l):
  if a<=t:
   txt(im,b,1365+round(11*(1-sm((t-a)/.14))),49,'white',False,width=833);break
 return im
def globe(t,ks):
 global keys
 keys=ks
 im=earth(t,0,0)
 for (a,*p),(b,*q) in zip(ks,ks[1:]):
  if t<=b:break
 h=sm((t-a)/(b-a));lo,la=[radians(l+(r-l)*h) for l,r in zip(p,q)][:2];R=p[2]*(q[2]/p[2])**h
 def xy(l,r):
  l=radians(l)-lo;r=radians(r)
  return round(540+R*cos(r)*sin(l)),round(865-R*(sin(r)*cos(la)-cos(r)*sin(la)*cos(l)))
 return im,xy
sand=[(-16,18),(-16,23),(-10,29),(-5,31),(5,33),(10,32),(15,30),(24,31),(32,30),(36,21),(37,17),(31,16),(24,15),(14,14),(5,15),(-4,15)]
def green(im,xy,u):
 p=[xy(*v) for v in sand]
 mask=np.zeros((H,W),np.uint8);cv.fillPoly(mask,[np.int32(p)],255)
 mask=cv.GaussianBlur(cv.resize(mask,(270,480)),(17,17),3)
 a=np.array(im);l=cv.cvtColor(a,cv.COLOR_RGB2GRAY)
 g=cv.merge([cv.convertScaleAbs(l,alpha=.24),cv.convertScaleAbs(l,alpha=.81),cv.convertScaleAbs(l,alpha=.36)])
 h=cv.resize(mask,(W,H)).astype('f')/255
 h*=np.clip((u*1.45-.05-np.arange(W)/W)*4,0,1)[None,:]
 return Image.fromarray(cv.blendLinear(a,g,1-h,h))
def plume(im,xy,t,k,tail=0):
 d=ImageDraw.Draw(im,'RGBA')
 for i,(u,v,w) in enumerate(dust):
  h=(u+t*.33)%1
  if not tail<h<k:continue
  x,y=xy(15-76*h+4*(v-.5),18-22*h+8*sin(h*pi)+(w+v-1)*10+1.3*sin(h*15+t+u*5))
  r=int(15+22*v)
  dot(d,x,y,r,(251,180,81,34));dot(d,x,y,3,(255,230,157,179))
 for j in range(3):
  h=(t*.41+j*.32)%1
  if tail<h<k:
   p=[xy(15-76*b,18-22*b+8*sin(b*pi)+(j-1)*3) for b in np.linspace(max(0,h-.14),h,21)]
   d.line(p,(255,237,173,208),4);x,y=p[-1];d.polygon([(x-9,y+3),(x+11,y-11),(x+14,y+5)],fill='white')
r=np.random.default_rng(911)
n=800
yy,xx=np.mgrid[:n,:n].astype('f')-n/2;radius=np.sqrt(xx**2+yy**2);angle=np.arctan2(yy,xx)
noise=sum(cv.resize(r.normal(0,1,(k,k)).astype('f'),(n,n),interpolation=cv.INTER_CUBIC)*w for k,w in [(12,.29),(36,.28),(90,.255),(177,.22),(356,.15),(800,.08)])
def cyclone(u):
 im,xy=globe(27.37+u,[(27.37,-46,19,1440),(28.72,-49,21,1890)])
 x,y=xy(-44-u*5,18+u*2)
 theta=angle+.59*u+4.1*np.log(1+radius/140)
 q=cv.remap(noise,400+radius*np.cos(theta),400+radius*np.sin(theta),cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT)
 a=radius+11*q
 z=(1-sm(0))*np.clip((a-20)/11,0,1)*np.clip((382-a)/175,0,1)
 cloud=np.clip(.94-a/400+.26*np.cos(4*theta+q*1.7)+q*.51+np.exp(-((a-44)/23)**2),0,1)*z
 diffuse=np.clip(235+11*q+np.gradient(cloud)[0]*136,130,255).astype('uint8')
 layer=Image.fromarray(cv.merge([diffuse,diffuse,cv.add(diffuse,9)]))
 im.paste(layer,(x-400,y-400),Image.fromarray(np.uint8(245*cloud)))
 return im
