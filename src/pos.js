// Revelação da imagem: luz em HDR, brilho das chamas, cor de filme
import * as THREE from 'three';
const V = `in vec3 position; out vec2 u; void main(){u=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}`;
const P = 'precision highp float; in vec2 u; out vec4 sai;\n';
const mat = (f, un, ex = {}) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: V, fragmentShader: P + f, uniforms: un, depthTest: false, depthWrite: false, ...ex });
export class Revela {
  constructor(r, q) {
    this.r = r; this.q = q; this.cena = new THREE.Scene(); this.cam = new THREE.Camera(); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); this.tela = new THREE.Mesh(g); this.tela.frustumCulled = false; this.cena.add(this.tela);
    this.desce = mat(`uniform sampler2D t; uniform vec2 p; uniform float prim; vec3 s(vec2 o){vec3 c=texture(t,u+o*p).rgb; if(prim>.5){float l=max(c.r,max(c.g,c.b)); c*=smoothstep(.55,1.6,l); c=min(c,vec3(24.));c/=1.+l*.06;} return c;}
      void main(){ vec3 c=s(vec2(0.))*4.; c+=s(vec2(-1.,-1.))+s(vec2(1.,-1.))+s(vec2(-1.,1.))+s(vec2(1.,1.)); c+=(s(vec2(-2.,0.))+s(vec2(2.,0.))+s(vec2(0.,-2.))+s(vec2(0.,2.)))*.5; sai=vec4(c/10.,1.); }`, { t: { value: null }, p: { value: new THREE.Vector2() }, prim: { value: 0 } });
    this.sobe = mat(`uniform sampler2D t; uniform vec2 p; uniform float f; void main(){ vec3 c=texture(t,u).rgb*4.; c+=(texture(t,u+vec2(p.x,0.)).rgb+texture(t,u-vec2(p.x,0.)).rgb+texture(t,u+vec2(0.,p.y)).rgb+texture(t,u-vec2(0.,p.y)).rgb)*2.; c+=texture(t,u+p).rgb+texture(t,u-p).rgb+texture(t,u+vec2(p.x,-p.y)).rgb+texture(t,u+vec2(-p.x,p.y)).rgb; sai=vec4(c/16.*f,1.); }`, { t: { value: null }, p: { value: new THREE.Vector2() }, f: { value: 1 } }, { blending: THREE.AdditiveBlending, transparent: true });
    this.fim = mat(`uniform sampler2D t,b; uniform float bf,ex,tp,asp,ent,nev; uniform vec2 px;
      vec3 filme(vec3 x){ // curva macia, segura o fogo sem estourar em branco
        const mat3 A=mat3(.842479,.0423282,.0423756,.0784336,.878468,.0784336,.0792237,.0791661,.879142); const mat3 B=mat3(1.19688,-.0528968,-.0529716,-.0980208,1.15190,-.0980434,-.0990297,-.0989611,1.15107);
        x=A*x; x=clamp((log2(max(x,1e-10))+12.47393)/16.5,0.,1.); vec3 x2=x*x,x4=x2*x2; x=15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232; 
        float l=dot(x,vec3(.2126,.7152,.0722)); x=pow(max(x,0.),vec3(1.18)); l=pow(l,1.18); x=l+(x-l)*1.32; x=B*x; return clamp(x,0.,1.); }
      float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
      float vr(vec2 p){ vec2 i=floor(p),f=p-i; f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
      void main(){ vec3 c=texture(t,u).rgb; 
        vec2 d=(u-.5)*vec2(asp,1.); c+=texture(b,u).rgb*bf; c*=ex; float v=dot(d,d); c*=mix(1.,.38,smoothstep(.12,1.15,v)); c=filme(c)*ent; 
        if(nev>.002){ vec2 p=u*vec2(asp,1.)*2.3; vec2 w=vec2(vr(p*1.1+tp*.045),vr(p*1.1+7.3-tp*.038)); float n=vr(p+w*1.7+vec2(tp*.055,0.))*.55+vr(p*2.1+w*2.3-vec2(tp*.08,tp*.02))*.30+vr(p*4.3+w*3.+tp*.05)*.15; float l=dot(c,vec3(.3,.55,.15)); c=mix(c,vec3(l)*vec3(.80,.92,1.10),nev*.72); c=mix(c,mix(vec3(.20,.235,.28),vec3(.52,.57,.62),smoothstep(.25,.80,n)),nev*clamp(.24+.70*smoothstep(.24,.80,n)+.24*(.5-u.y),0.,.90)); } // neblina: a mesa esperando o mestre
        c+=(h(gl_FragCoord.xy+fract(tp)*371.)-.5)*(.020*(1.-c)+.004); sai=vec4(c,1.); }`, { t: { value: null }, b: { value: null }, bf: { value: .055 }, ex: { value: 1 }, tp: { value: 0 }, asp: { value: 1 }, ent: { value: 1 }, nev: { value: 0 }, px: { value: new THREE.Vector2() } });
    this.simples = null;
  }
  tamanho(w, h) {
    this.solta(); const t = { type: THREE.HalfFloatType, format: THREE.RGBAFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, depthBuffer: false };
    this.hdr = new THREE.WebGLRenderTarget(w, h, { ...t, depthBuffer: true, samples: this.q.msaa }); this.w = w; this.h = h; this.n = []; let a = w >> 1, b = h >> 1;
    for (let i = 0; i < this.q.brilho && a > 8 && b > 8; i++) { this.n.push(new THREE.WebGLRenderTarget(a, b, t)); a >>= 1; b >>= 1; }
    this.fim.uniforms.asp.value = w / h;
  }
  solta() { this.hdr && this.hdr.dispose(); (this.n || []).forEach(x => x.dispose()); }
  passa(m, alvo, limpa = true) { this.tela.material = m; const ac = this.r.autoClear; this.r.autoClear = limpa; this.r.setRenderTarget(alvo); this.r.render(this.cena, this.cam); this.r.autoClear = ac; }
  mostra(t) {
    let f = this.hdr; const n = this.n, D = this.desce.uniforms, S = this.sobe.uniforms;
    n.forEach((k, i) => { D.t.value = f.texture; D.p.value.set(1 / f.width, 1 / f.height); D.prim.value = i === 0 ? 1 : 0; this.passa(this.desce, k); f = k; });
    for (let i = n.length - 1; i > 0; i--) { S.t.value = n[i].texture; S.p.value.set(1 / n[i].width, 1 / n[i].height); S.f.value = 1.0; this.passa(this.sobe, n[i - 1], false); }
    const F = this.fim.uniforms; F.t.value = this.hdr.texture; F.b.value = n[0] ? n[0].texture : null; F.tp.value = t; this.passa(this.fim, null);
  }
}
