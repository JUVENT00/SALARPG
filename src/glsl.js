// Pedaços de sombreador que todo mundo usa
export const COMUM = /* glsl */`
precision highp float; precision highp int; precision highp sampler2DArray;
const float PI=3.14159265;
float s01(float x){return clamp(x,0.,1.);}
float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
`;
export const LUZES = /* glsl */`
uniform vec3 uCam; uniform vec3 uLp[4]; uniform vec3 uLc[4]; uniform vec3 uSH[9]; uniform sampler2D uAmb; uniform float uAmbF;
vec3 ambiente(vec3 n){ // harmonicos esfericos da sala na cadeira
  vec3 r=uSH[0]+uSH[1]*n.y+uSH[2]*n.z+uSH[3]*n.x+uSH[4]*(n.x*n.y)+uSH[5]*(n.y*n.z)+uSH[6]*(3.*n.z*n.z-1.)+uSH[7]*(n.x*n.z)+uSH[8]*(n.x*n.x-n.y*n.y);
  return max(r,vec3(0.));
}
vec3 espelho(vec3 d,float rug){ vec2 uv=vec2(atan(d.z,d.x)*.15915494+.5,acos(clamp(d.y,-1.,1.))*.31830989); vec4 c=textureLod(uAmb,uv,rug*6.); return c.rgb*uAmbF; }
float D_ggx(float nh,float a){float a2=a*a;float d=nh*nh*(a2-1.)+1.;return a2/(d*d+1e-6);}   // sem /PI: a luz ja vem dividida
float V_sm(float nl,float nv,float a){float k=a*.5;return .25/((nl*(1.-k)+k)*(nv*(1.-k)+k)+1e-4);}
vec3 F_sch(vec3 f0,float vh){float f=pow(1.-vh,5.);return f0+(1.-f0)*f;}
`;
export const OSSOS = /* glsl */`
uniform mat4 uMundo; uniform vec4 uOsso[48];
vec3 ossoP(vec3 p,float i){int k=int(i+.5)*3;vec4 q=vec4(p,1.);return vec3(dot(uOsso[k],q),dot(uOsso[k+1],q),dot(uOsso[k+2],q));}
vec3 ossoV(vec3 p,float i){int k=int(i+.5)*3;return vec3(dot(uOsso[k].xyz,p),dot(uOsso[k+1].xyz,p),dot(uOsso[k+2].xyz,p));}
vec3 peleP(vec3 p,vec3 o){return mix(ossoP(p,o.x),ossoP(p,o.y),o.z);}
vec3 peleV(vec3 p,vec3 o){return mix(ossoV(p,o.x),ossoV(p,o.y),o.z);}
`;
