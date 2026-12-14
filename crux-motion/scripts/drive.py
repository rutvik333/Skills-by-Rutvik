import numpy as np,moderngl as gl,random,sys,cv2 as cv
from math import *
from pyrr import Matrix44
from PIL import Image
random.seed(44);R=random.uniform
ctx=gl.create_standalone_context(**({'backend':'egl'} if sys.platform.startswith('linux') else {}));W,H=1080,1920
fb=ctx.simple_framebuffer((W,H));fb.use()
pr=ctx.program(vertex_shader='''#version 330
in vec3 v,c;uniform mat4 vp;uniform vec3 shift;out vec3 p,col;
void main(){p=v+shift;col=c;gl_Position=vp*vec4(p,1);}
''',fragment_shader='''#version 330
in vec3 p,col;out vec4 frag;uniform vec3 eye;uniform float car;
float rand(vec2 a){vec3 q=fract(a.xyx*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
void main(){
vec3 d=normalize(p-eye);float dist=length(p-eye);float sun=max(0.,dot(d,normalize(vec3(.112,1.,.155))));
vec3 fog=mix(vec3(.99,.81,.58),vec3(.52,.72,.79),smoothstep(0.,.65,d.z));
vec3 c=col;
if(col.x<0.){c=mix(vec3(1.,.76,.5),vec3(.17,.6,.87),smoothstep(-.05,.53,d.z));
c+=vec3(1.,.87,.6)*(pow(sun,58.)*.48+pow(sun,1800.)*.84);}
else{
if(col.z>1.5){vec2 a=p.xy;float grain=rand(floor(a*52.));float k=rand(floor(a*vec2(33.,.25)));
c=vec3(.182,.193,.212)+.065*(grain-.5)+.033*(k-.5);
float x=abs(a.x);if(abs(x-4.17)<.095 || (x<.075&&mod(a.y,7.)<3.65)) c=vec3(.99,.96,.86);
if(x>4.45)c=vec3(.48,.415,.33)+.14*grain;
c*=1.-.76*(1.-smoothstep(.81,1.14,length((a-vec2(1.84,car-.21))/vec2(1.33,2.65))));
c*=1.-.38*smoothstep(-.7,4.8,x)*(.56+.21*sin(a.y*1.3+x)+.18*cos(a.y*3.2-a.x*2.)+.15*sin(a.y*5.7));
}
if(col.g>col.r*1.03 && col.g>col.b*1.1){vec2 st=p.xy+p.z*vec2(.41,.69);c*=.68+.21*rand(floor(st*6.))+.18*rand(floor(st*2.))+.16*sin(st.x*2.+st.y*1.4);c*=.67+.33*smoothstep(.0,5.,p.z);}
c=mix(c,fog,1.-exp(-dist*.0046));c+=vec3(1.,.61,.21)*pow(sun,45.)*.23;}
frag=vec4(c,1);}
''')
ctx.enable(gl.DEPTH_TEST)
A=[]
def color(h):return np.array(bytes.fromhex(h).hex() and list(bytes.fromhex(h)))/255 if isinstance(h,str) else np.asarray(h)
def quad(a,b,c,d,h):
 w=tuple(color(h));A.extend([(*q,*w) for q in (a,b,c,a,c,d)])
def box(x,y,z,w,l,h,c):
 x0,x1=x-w/2,x+w/2;y0,y1=y-l/2,y+l/2;z0,z1=z-h/2,z+h/2
 v=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];co=color(c)
 quad(*[(a,b,z1) for a,b in v],co*1.06)
 for i,(a,b) in enumerate(v):
  j,k=v[(i+1)%4];quad((a,b,z0),(j,k,z0),(j,k,z1),(a,b,z1),co*[.79,.96,1,.68][i])
def tire(x,y,z,r,l,axis,c):
 for i in range(24):
  def q(j,u,r):
   a=j*pi/12;v=r*cos(a);w=r*sin(a)
   return (x+u,y+v,z+w) if axis==0 else (x+v,y+u,z+w)
  h=l/2;quad(q(i,h,r),q(i,-h,r),q(i+1,-h,r),q(i+1,h,r),color(c)*(.78+.2*sin(i*pi/12)))
  for b in [-h,h]:quad(q(i,b,r),q(i+1,b,r),q(i,b,0),q(i,b,0),c)
def bake():
 v=ctx.buffer(np.array(A,'f').tobytes());A.clear();return ctx.vertex_array(pr,[(v,'3f 3f','v','c')])
dark='161c24';orange='ff9419';silver='c3cdd2'
box(0,0,.55,2.09,4.5,.46,dark);box(0,0,.96,2.02,4.48,.73,orange)
box(0,-.42,1.61,1.94,3.36,.76,'193342');box(0,-.42,2.01,2.02,3.5,.14,orange)
for x in [-.95,.95]:
 for y in [-2.04,-.93,.18,1.21]:box(x,y,1.61,.1,.11,.77,orange)
 box(x,1.12,1.49,.44,.22,.19,dark);box(x,-.39,2.16,.075,3.24,.1,dark)
 for y in [-1.47,1.45]:
  box(x,y,.94,.42,1.19,.15,dark)
  tire(x,y,.47,.48,.4,0,dark);tire(x,y,.47,.27,.415,0,silver);tire(x,y,.47,.16,.431,0,dark)
 box(x*.9,-2.27,1.08,.26,.09,.39,'ff2414');box(x*.9,-2.33,1.14,.21,.04,.06,'ffede0')
box(0,-.46,2.1,1.65,2.51,.074,dark)
for j in range(8):box(0,-1.59+j*.32,2.16,1.73,.095,.084,'53606a')
box(0,-2.28,.51,2.16,.19,.18,dark);box(0,-2.39,.54,.56,.04,.16,silver)
for r,l,c in [(.516,.35,dark),(.293,.37,silver),(.185,.39,'313942'),(.084,.4,orange)]:tire(0,-2.33,1.23,r,l,1,c)
car=bake()
quad((-800,600,-400),(800,600,-400),(800,600,900),(-800,600,900),(-1,0,0))
quad((-600,-300,-.19),(600,-300,-.19),(600,600,-.19),(-600,600,-.19),'284b2c')
for k in range(5):
 y=140+63*k;prev=None
 for i in range(-180,181):
  x=i*2;h=(10+9*k)*(1+.32*sin(i*.15+k)+.18*cos(i*.27-k)+.06*sin(i*.82))+R(-2,2)
  if prev:quad((x-2,y,0),(x,y,0),(x,y,h),prev,color('254f48')*R(.83,1.15))
  prev=(x,y,h)
def tree(x,y,r):
 h=r*R(1.2,2.05);box(x,y,h*.46,.24,.24,h,'56452d')
 base=color(random.choice(['296339','548134','44762b','204c32','366936','38604a','738f38']))*R(.72,1.17)
 for j in range(4):
  xx=x+R(-.5,.5)*r;yy=y+R(-.5,.5)*r;zz=h+r*j*.29;rr=r*R(.59,1.02)
  rings=[]
  for level,rad in [(-.79,.21),(-.26,.93),(.38,.91),(.85,.27)]:
   ring=[(xx+rr*rad*cos(i*pi/4),yy+rr*rad*sin(i*pi/4),zz+(level+R(-.13,.13))*rr) for i in range(8)]
   if rings:
    for i in range(8):
     quad(ring[i],ring[i-1],rings[-1][i-1],rings[-1][i],base*R(.82,1.12)*(.82+.46*level+.17*cos(i*pi/4)))
   rings.append(ring)
  for i in range(8):quad(ring[i],ring[i-1],(xx,yy,zz+rr),(xx,yy,zz+rr),base*1.34)
for i in range(485):
 x=random.choice([-1,1])*R(8.7,63);y=R(-63,144);tree(x,y,min(abs(x)-5.4,R(2,7)) if abs(y-33-5*sin(.15*x))>7 else .02)
for y in range(-65,145,4):
 for s in [-1,1]:tree(s*R(7.4,9.5),y,R(1.25,2.6) if abs(y-33-5*sin(.15*s*8))>6 else .02)
for i in range(390):tree(random.choice([-1,1])*R(5.93,15),R(-65,88),R(.43,1.15))
bg=bake()
for i in range(208):
 x,y=R(-12,12),R(7,126)
 if abs(y-33-5*sin(.15*x))>7:tree(x,y,R(1.5,5))
for x in range(-38,38):
 y=33+5*sin(.15*x);yy=33+5*sin(.15*(x+1));quad((x,y-6,.12),(x,y+6,.12),(x+1,yy+6,.12),(x+1,yy-6,.12),'38848a')
 for i in range(4):
  s=R(-5,5);quad((x,y+s,.14),(x,y+s+.08,.14),(x+.71,yy+s+.08,.14),(x+.71,yy+s,.14),'87c2bc')
for i in range(8):
 x=i*1.1-3.85;box(x,4,1,1.1,.18,.44,'ffad19' if i%2 else dark)
for x in [-3,3]:box(x,4,.5,.15,.18,1,dark)
end=bake()
def highway(limit):
 quad((-5,-110,0),(5,-110,0),(5,limit,0),(-5,limit,0),(0,0,2))
 for y in range(-100,limit,7):
  for x in [-4.69,4.69]:
   box(x,y,.51,.137,.14,1.02,'faf7dc');box(x,y,.72,.143,.145,.31,dark);box(x,y,.95,.149,.15,.18,'ff6614')
 return bake()
roads=[highway(185),highway(5)]
def smooth(v):
 u=min(1,max(0,v));return u*u*(3-2*u)
def draw(t):
 second=t>10;u=t-14.96 if second else t
 if 7<t<10:
  y=-50+25*(t-7);eye=(2.2,y-10,10+4*sin(t-7));target=(.81,y+1,1.1)
 elif not second:
  v=smooth(u/2.45);y=-45+22*u
  eye=(-0.55+2.45*v,y-8-5*v,4.25+8*v);target=(1.64,y+.96,1.2)
 else:
  v=smooth((u-2.05)/3.91);y=-34*max(0,1-u/3.4)**2
  eye=(1.8-4*sin(v*pi*.76),y-10+18*v,7.5+25*v);target=(1.65-2*v,y+1.0+40*v,.87+8*v)
 m=Matrix44.perspective_projection(70,W/H,.15,1200)*Matrix44.look_at(eye,target,(0,0,1))
 pr['vp'].write(np.asarray(m,'f').tobytes());pr['eye'].value=eye;pr['car'].value=y
 fb.clear(.37,.68,.85);pr['shift'].value=(0,0,0);bg.render();roads[int(second)].render()
 if second:end.render()
 pr['shift'].value=(1.84,y,0);car.render()
 return Image.frombytes('RGB',(W,H),fb.read(components=3)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
if __name__=='__main__':
 out=Image.new('RGB',(1080,960))
 for i,t in enumerate([0,1,7.7,15,17,18,19.5,21]):out.paste(draw(t).resize((270,480)),(270*(i%4),480*(i//4)))
 out.save('drive.jpg',quality=95)
