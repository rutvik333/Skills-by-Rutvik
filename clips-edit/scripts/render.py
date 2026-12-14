import cv2,numpy as np,sys,functools
from PIL import Image,ImageFont,ImageDraw
cv2.setNumThreads(1)
from pathlib import Path
import json,subprocess as sp
base=str(Path(__file__).resolve().parents[1]/'assets')+'/'
faces=[('montserrat/Montserrat_700Bold',42,5),('cormorant-garamond/CormorantGaramond_700Bold',83,8),('poppins/Poppins_700Bold_Italic',46,5),('bebas-neue/BebasNeue_400Regular',104,5)]
@functools.lru_cache(None)
def lettering(txt,n):
 name,size,gap=faces[n];ft=ImageFont.truetype(base+name+'.ttf',size)
 widths=[ft.getlength(ch)+gap for ch in txt];w=int(sum(widths)+100);im=Image.new('L',(w,180));draw=ImageDraw.Draw(im)
 x=50
 for ch,d in zip(txt,widths):
  draw.text((x,90),ch,font=ft,anchor='lm',fill=255);x+=d
 a=np.array(im);ys,xs=np.nonzero(a);return a[ys.min():ys.max()+1,xs.min():xs.max()+1].astype('f')/255
def ease(v):
 v=np.clip(v,0,1);return v*v*(3-2*v)
def frame(im,k,titles):
 for text,a,b,y,n,tint in titles:
  if not a<=k<b:continue
  q=k-a;end=b-k;u=q/(b-a);accent=n in (1,3)
  src=lettering(text,n);h,w=src.shape;z=.968+.068*u+.095*(1-ease(q/17))+.05*(1-ease(end/12))
  z*=min(1,835/w)
  m=np.zeros((250,920),'f')
  offset=(1-ease(q/19))*(24 if accent else 13)-10*(1-ease(end/13))
  trans=np.array([[z,0,460-w*z/2],[0,z,125-h*z/2+offset]])
  m=cv2.warpAffine(src,trans,(920,250),flags=2)
  if accent:m*=ease((q-2-((np.arange(250)[:,None]-125)/h+.5)*9)/9)
  else:m*=ease((q-((np.arange(920)-460)/w+.5)*min(16,len(text)*1.15))/9)
  m*=ease(end/14)
  blur=3.3*(1-ease(q/15))+4*(1-ease(end/12))
  if blur>.3:m=cv2.GaussianBlur(m,(0,0),blur)
  small=cv2.resize(m,(230,63),interpolation=3)
  def halo(r):return cv2.resize(cv2.GaussianBlur(small,(0,0),r),(920,250))[:,:,None]
  glow=halo(2.2)*.71+halo(6)*1.08
  dark=halo(9)
  c=np.array([162,255,84] if tint==1 else [67,59,255],'f')
  white=np.array([248,254,255],'f')
  rgb=white if not accent else .49*white+.51*c
  region=im[y-125:y+125,80:1000]
  v=region.astype('f')*(1-np.minimum(.6,dark*3.6))
  v=255-(255-v)*(1-np.minimum(1,glow*c/255))
  m=np.clip(m[:,:,None],0,1)
  region[:]=np.clip(v*(1-m)+rgb*m,0,255)
 return im

def render(src,plan,dest,music=None):
 cfg=json.loads(Path(plan).read_text(encoding='utf-8-sig'))
 probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',src]))
 audio=any(x['codec_type']=='audio' for x in probe['streams'])
 cues=[]
 for text,a,b,y,face,tint in cfg.get('captions',[]):
  if not text.strip() or not 0<=a<b or not 125<=y<=955 or face not in range(4) or tint not in (1,2):
   raise ValueError('Invalid caption '+repr(text))
  cues.append((text,round(60*a),round(60*b),y,face,tint))
 shots=cfg.get('shots',[])
 crop=cfg.get('crop')
 vf=(('crop=' + ':'.join(str(int(x)) for x in crop)+',') if crop else '')+'fps=60,scale=1080:1080:force_original_aspect_ratio=increase:flags=lanczos,setsar=1'
 decoder=['ffmpeg','-v','error','-i',src,'-an','-vf',vf,'-pix_fmt','rgb24','-f','image2pipe','-vcodec','ppm','-']
 # PPM carries its dimensions, including after portrait rotation or bar removal.
 cmd=['ffmpeg','-v','error','-n','-f','rawvideo','-s','1080x1080','-pix_fmt','bgr24','-r','60','-i','-','-i',src]
 if music:
  cmd+=['-stream_loop','-1','-i',music]
  bed='[2:a]aresample=48000,volume='+str(float(cfg.get('gain',.22)))+'[bed]'
  if audio:
   bed+=';[1:a]aresample=48000,asplit[voice][key];[bed][key]sidechaincompress=threshold=0.06:ratio=5:attack=15:release=280[duck];[voice][duck]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.82:level=0:latency=1,apad[out]'
  else:bed+=';[bed]anull[out]'
  cmd+=['-filter_complex',bed,'-map','0:v','-map','[out]']
 else:cmd+=['-map','0:v','-map','1:a?']
 cmd+=['-vf','scale=1080:1080:out_color_matrix=bt709,format=yuv420p,pad=1080:1920:0:420:black','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','veryfast','-crf','13','-threads','5','-c:a','aac','-b:a','320k','-shortest','-movflags','+faststart',dest]
 if audio and not music:cmd[cmd.index('-shortest'):cmd.index('-shortest')]=['-af','apad']
 with sp.Popen(decoder,stdout=sp.PIPE) as dec,sp.Popen(cmd,stdin=sp.PIPE) as enc:
  k=0
  try:
   while dec.stdout.readline()==b'P6\n':
    w,h=map(int,dec.stdout.readline().split())
    if dec.stdout.readline().strip()!=b'255':raise ValueError('Expected RGB8')
    im=np.frombuffer(dec.stdout.read(w*h*3),'u1').reshape(h,w,3)
    t=k/60
    cx=cy=.5
    z=1
    for a,b,x,y,endx,endy,zoom in shots:
     if a<=t<b:
      u=float(ease((t-a)/(b-a)))
      cx=x+(endx-x)*u
      cy=y+(endy-y)*u
      z=1+(max(1,zoom)-1)*u
      break
    hit=max([0]+[np.exp(-(t-i)*19) for i in cfg.get('impacts',[]) if 0<=t-i<.26])
    side=round(1080/(z+.08*hit))
    x=int(np.clip(cx*w-side/2,0,w-side))
    y=int(np.clip(cy*h-side/2,0,h-side))
    pic=cv2.cvtColor(im[y:y+side,x:x+side],cv2.COLOR_RGB2BGR)
    if side!=1080:pic=cv2.resize(pic,(1080,1080),interpolation=2)
    if hit:
     pic=cv2.convertScaleAbs(cv2.GaussianBlur(pic,(0,0),max(.2,hit*4),sigmaY=.6),alpha=1+.12*hit,beta=27*hit)
    enc.stdin.write(frame(pic,k,cues).tobytes())
    k+=1
  finally:
   enc.stdin.close()
   dec.stdout.close()
  if dec.wait() or enc.wait() or not k:raise RuntimeError('Render failed. Check inputs and FFmpeg logs.')
  print(k,'frames rendered')
if __name__=='__main__':render(*sys.argv[1:])
