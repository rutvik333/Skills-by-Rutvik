"""Render a timed, editable shot list. One frame is streamed at a time."""
from world import *
import argparse
def shot(s,u,t):
 kind=s['kind']
 if kind in ('drive','stop'):
  import drive
  im=drive.draw(2.41*u if kind=='drive' else 14.96+5.95*u)
 elif kind in ('dunes','forest','wind'):
  import landscape
  im=landscape.fly(2.72*u,int(kind=='forest'))
  d=ImageDraw.Draw(im,'RGBA')
  if kind=='wind':
   for h,v,w in dust:
    b=(h+u*(.9+w*.36))%1;x=1200-1330*b;y=1190-b*640+143*sin(b*6+v*3+w)+226*(v-.5)
    dot(d,x,y,29+int(w*39),(255,197,118,11));dot(d,x,y,int(w*6+2),(255,226,147,158))
  if s.get('rain'):
   for a,b,w in dust:
    x=a*1100;y=(b+u*3)%1*1920;d.line((x,y,x-8,y+65*w),(206,238,255,153),2)
 elif kind=='storm':im=cyclone(u*1.34)
 elif kind=='bars':
  im=Image.new('RGB',(1080,1920),'#061e30');d=ImageDraw.Draw(im)
  rows=s['values'];mx=max(v for _,v in rows)
  for i,(name,v) in enumerate(rows):
   y=535+i*int(700/len(rows));w=740*sm((u-i*.06)*2)*v/mx
   txt(im,f"{name}   {v:g}",y,54)
   d.rounded_rectangle((155,y+43,895,y+79),15,'#17405a')
   if w>4:d.rounded_rectangle((155,y+43,155+w,y+79),min(15,w/2),gold if not i else mint)
 elif kind in ('globe','dust','green'):
  a=s.get('start',[-26,9,679]);b=s.get('end',[-27,9,710])
  im,xy=globe(u,[(0,*a),(1,*b)])
  if kind=='dust':plume(im,xy,t,sm(u*1.3))
  if kind=='green':im=green(im,xy,sm(u*1.2))
  if 'path' in s:
   p=np.array([xy(*v) for v in s['path']]);h=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
   v=sm(u*1.16)*h[-1]
   pts=list(map(tuple,p[h<v].tolist()))+[tuple(int(np.interp(v,h,p[:,i])) for i in range(2))]
   if len(pts)>1:
    for c,w in [('#231f19',16),('#ffb833',10),('#fff9c8',4)]:ImageDraw.Draw(im).line(pts,c,w,joint='curve')
   pin(im,*pts[-1],t)
  for lon,lat,name in s.get('pins',[]):
   x,y=xy(lon,lat);pin(im,x,y,t);title(im,name,x,y-73,48)
 else:raise ValueError('Add a scene implementation for '+kind)
 if s.get('label'):txt(im,s['label'],375,66,gold,width=810)
 return im
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('story');ap.add_argument('output');ap.add_argument('--audio');ap.add_argument('--sheet',action='store_true')
 a=ap.parse_args();data=json.loads(Path(a.story).read_text(encoding='utf8'))
 shots=data['shots'];caps=data.get('captions',[])
 duration=shots[-1]['until'];starts=[0]+[s['until'] for s in shots[:-1]]
 if any(s['until']<=b for s,b in zip(shots,starts)):raise ValueError('Shot times must increase')
 if a.audio:
  duration=float(sp.check_output(['ffprobe','-v','error','-select_streams','a:0','-show_entries','stream=duration','-of','csv=p=0',a.audio]))
  if abs(duration-shots[-1]['until'])>.15:raise ValueError(f'Retime storyboard to audio length {duration:.3f} seconds')
 def frame(t):
  i=max(i for i,b in enumerate(starts) if t>=b);s=shots[i]
  return caption(shot(s,min(1,(t-starts[i])/(s['until']-starts[i])),t),t,caps)
 if a.sheet:
  out=Image.new('RGB',(810,480*ceil(len(shots)/3)))
  for i,s in enumerate(shots):out.paste(frame((starts[i]+s['until'])/2).resize((270,480)),(270*(i%3),480*(i//3)))
  out.save(a.output);return
 cmd='ffmpeg -v error -y -f rawvideo -s 1080x1920 -pix_fmt rgb24 -r 30 -i -'.split()
 if a.audio:
  codec=sp.check_output(['ffprobe','-v','error','-select_streams','a:0','-show_entries','stream=codec_name','-of','csv=p=0',a.audio]).strip()
  cmd+=['-i',a.audio,'-map','0:v','-map','1:a:0']+(['-c:a','copy'] if codec==b'aac' else ['-c:a','aac','-b:a','256k'])
 proc=sp.Popen(cmd+'-c:v libx264 -preset veryfast -crf 15 -threads 4 -pix_fmt yuv420p -movflags +faststart'.split()+[a.output],stdin=-1)
 try:
  for i in range(ceil(duration*30-1e-6)):proc.stdin.write(frame(i/30).tobytes())
 finally:
  proc.stdin.close();code=proc.wait()
 if code:raise RuntimeError('FFmpeg failed')
if __name__=='__main__':main()
