from drive import ctx,fb,Matrix44,gl,np,cv,W,H,Image,sin,cos
p=ctx.program(vertex_shader="""#version 330
uniform mat4 vp;
in vec3 pos,tint;out vec3 P,C;
void main(){P=pos;C=tint;gl_Position=vp*vec4(pos,1);}
""",fragment_shader="""#version 330
uniform vec3 eye;uniform float t,jungle;
in vec3 P,C;out vec4 frag;
float hash(vec2 a){vec3 q=fract(a.xyx*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
void main(){
vec3 d=normalize(P-eye);float sun=max(0.,dot(d,normalize(vec3(.175,1.,.121))));
vec3 haze=mix(vec3(1.,.751,.455),vec3(.83,.858,.76),jungle);
vec3 c=C;
if(C.r<0.){
c=mix(haze,vec3(.15,.51,.73),smoothstep(-.04,.48,d.z));
c+=vec3(1.,.89,.55)*(.58*pow(sun,42.)+.99*pow(sun,2200.));
}else{
vec2 a=P.xy;float v=hash(floor(a*29.));
if(jungle<.5){
float u=sin(a.x*8.+1.8*a.y+sin(a.y*.81)+.41*sin(a.x*1.5)-t*1.3);
c*=1.+.11*(v-.5)+.036*u;
}else if(P.z<.04){
c=vec3(.12,.36,.36)+vec3(.1,.12,.12)*sin(12.*a.y+sin(4.*a.x)+sin(11.*a.x+5.*a.y)+t*3.)*.35+.11*v;
}else{c*=.68+.5*hash(floor(a*5.))+.27*v;}
float dst=length(P-eye);
c=mix(c,haze,1.-exp(-dst*.0039));c+=pow(sun,52.)*vec3(.52,.29,.09);}
frag=vec4(c,1);}
""")
def vao(v,i):
 return ctx.vertex_array(p,[(ctx.buffer(np.asarray(v,'f').tobytes()),'3f 3f','pos','tint')],ctx.buffer(np.asarray(i,'i').tobytes()))
sky=vao([(x,570,z,-1,0,0) for x,z in [(-800,-800),(800,-800),(800,800),(-800,800)]],[0,1,2,0,2,3])
r=np.random.default_rng(4242)
def build(j):
 n=640
 y,x=np.mgrid[:n,:n].astype('f');x=(x/n-.5)*320;y=(y/n)**1.6*407-39
 def noise(k):return cv.resize(r.standard_normal((k,k)).astype('f'),(n,n),interpolation=2)
 if j:
  river=abs(x-14*np.sin(y*.065)-5*np.cos(y*.147)+4)
  hills=np.maximum(0,noise(9)*17+noise(23)*3+9)*np.clip((y-52)/90,0,1)
  z=(4+hills*.52+noise(84)*.57+noise(230)*.34+noise(430)*.21)*np.clip((river-4.9)/3,0,1)
  z=np.maximum(z,0)
  col=np.stack([.17+.039*noise(57),.34+.043*noise(66),.149+.048*noise(64)],2)
 else:
  a=x*.115+y*.213+1.35*np.sin(.078*x+.035*y)+.53*noise(14)
  z=7*(1-np.abs(np.sin(a*.5))**1.2)+noise(9)*2+noise(26)*.5
  col=np.array([.941,.58,.24])
 dy,dx=np.gradient(z);dy/=np.gradient(y,axis=0);dx/=.5
 light=np.clip((.674-.83*dx-.38*dy)/np.sqrt(1+dx*dx+dy*dy),0,1)
 rgb=col*(.31+.93*light[:,:,None])+(0 if j else np.array([.1,.01,.012]))
 v=np.dstack([x,y,z,rgb]);i=np.arange(n*n).reshape(n,n)[:-1,:-1].reshape(-1,1)
 return vao(v,i+np.array([0,1,n,1,n+1,n]))
meshes=[build(0),build(1)]
def fly(t,j):
 if j:eye=(10-8*t,-18+t*14,32+4*t);look=(1+t*4,25+14*t,3)
 else:eye=(-12+t*5,-16+t*13,12.3+2*sin(t));look=(3+t*3,26+t*13,2.8)
 M=Matrix44.perspective_projection(63,W/H,.17,1200)*Matrix44.look_at(eye,look,(0,0,1))
 p['vp'].write(np.asarray(M,'f').tobytes());p['eye'].value=eye;p['t'].value=t;p['jungle'].value=j
 fb.clear(.75,.8,.86);sky.render();meshes[j].render()
 return Image.frombytes('RGB',(W,H),fb.read(components=3)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
if __name__=='__main__':
 out=Image.new('RGB',(1080,960))
 for i in range(8):out.paste(fly((i%4)*.8,i//4).resize((270,480)),(270*(i%4),480*(i//4)))
 out.save('land.jpg',quality=94)
