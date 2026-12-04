"""GPU renderer: nebula background, HDR additive particles with trails, Skia layers,
bloom, ACES tone mapping, grain. Everything is in top-left pixel coordinates; the
framebuffer is laid out so fbo.read() row 0 is the top row (no flips anywhere)."""
import numpy as np
import moderngl

VS_FULL = """
#version 410
out vec2 uv;
void main(){ vec2 p = vec2((gl_VertexID<<1)&2, gl_VertexID&2); uv = p; gl_Position = vec4(p*2.0-1.0,0,1); }
"""

FS_BG = """
#version 410
in vec2 uv; out vec4 o;
uniform float time; uniform vec3 colA; uniform vec3 colB; uniform float energy; uniform vec2 res; uniform vec2 focus;
float hash(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float noise(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f);
  return mix(mix(hash(i),hash(i+vec2(1,0)),f.x), mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x), f.y); }
float fbm(vec2 p){ float a=0.5, s=0.0; for(int i=0;i<6;i++){ s+=a*noise(p); p=p*2.03+vec2(17.1,9.2); a*=0.5; } return s; }
void main(){
  vec2 p = (uv-0.5)*vec2(res.x/res.y,1.0);
  float t = time*0.035;
  vec2 q = vec2(fbm(p*1.3+vec2(t,-t*0.7)), fbm(p*1.3+vec2(5.2-t*0.5,1.3+t)));
  float n = fbm(p*1.6 + 2.2*q + vec2(-t*0.6,t*0.4));
  float n2 = fbm(p*3.1 - 1.7*q + 11.0);
  vec3 base = vec3(0.004,0.005,0.012);
  vec3 c = base + colA*pow(n,3.4)*0.32*energy + colB*pow(n2,4.0)*0.20*energy;
  float d = length(p-focus*vec2(res.x/res.y,1.0));
  c += colA*0.07*energy*exp(-d*d*2.2);
  c *= 1.0 - 0.62*dot(p,p);
  o = vec4(max(c,0.0),1.0);
}
"""

VS_PT = """
#version 410
in vec3 ip; in vec3 ic;           // x,y,size   r,g,b
uniform vec2 res; out vec2 q; out vec3 col;
void main(){
  vec2 c = vec2(float(gl_VertexID&1), float((gl_VertexID>>1)&1))*2.0-1.0;
  q = c; col = ic;
  vec2 px = ip.xy + c*ip.z;
  gl_Position = vec4(px/res*2.0-1.0, 0, 1);
}
"""
FS_PT = """
#version 410
in vec2 q; in vec3 col; out vec4 o;
void main(){ float d = dot(q,q); if(d>1.0) discard; float a = exp(-d*5.5) + 0.18*exp(-d*1.6); o = vec4(col*a, 1.0); }
"""
FS_COPY = """
#version 410
in vec2 uv; out vec4 o; uniform sampler2D tex; uniform float k;
void main(){ o = vec4(texture(tex,uv).rgb*k,1.0); }
"""
FS_TRAIL = """
#version 410
in vec2 uv; out vec4 o; uniform sampler2D prev; uniform sampler2D fresh; uniform float k;
void main(){ o = vec4(max(texture(prev,uv).rgb*k, texture(fresh,uv).rgb),1.0); }
"""
FS_COMP = """
#version 410
in vec2 uv; out vec4 o;
uniform sampler2D bg; uniform sampler2D pt; uniform sampler2D glow; uniform sampler2D ui;
uniform float glowGain; uniform float uiGain; uniform float ptGain;
void main(){
  vec3 c = texture(bg,uv).rgb;
  vec4 u = texture(ui,uv);
  c = c*(1.0-u.a) + pow(u.rgb,vec3(2.2))*uiGain;
  c += texture(pt,uv).rgb*ptGain*0.52;
  vec4 g = texture(glow,uv);
  c += pow(g.rgb,vec3(2.2))*glowGain*0.72;
  o = vec4(c,1.0);
}
"""
FS_BRIGHT = """
#version 410
in vec2 uv; out vec4 o; uniform sampler2D tex; uniform float thr;
void main(){ vec3 c = texture(tex,uv).rgb; float l = max(c.r,max(c.g,c.b));
  float k = smoothstep(thr*0.6, thr*1.6, l); o = vec4(c*k,1.0); }
"""
FS_DOWN = """
#version 410
in vec2 uv; out vec4 o; uniform sampler2D tex; uniform vec2 px;
void main(){ vec3 s = texture(tex,uv).rgb*4.0;
  s += texture(tex,uv+px*vec2(-1,-1)).rgb + texture(tex,uv+px*vec2(1,-1)).rgb + texture(tex,uv+px*vec2(-1,1)).rgb + texture(tex,uv+px*vec2(1,1)).rgb;
  o = vec4(s/8.0,1.0); }
"""
FS_UP = """
#version 410
in vec2 uv; out vec4 o; uniform sampler2D tex; uniform vec2 px;
void main(){ vec3 s = vec3(0);
  s += texture(tex,uv+px*vec2(-2,0)).rgb + texture(tex,uv+px*vec2(2,0)).rgb + texture(tex,uv+px*vec2(0,-2)).rgb + texture(tex,uv+px*vec2(0,2)).rgb;
  s += (texture(tex,uv+px*vec2(-1,-1)).rgb + texture(tex,uv+px*vec2(1,-1)).rgb + texture(tex,uv+px*vec2(-1,1)).rgb + texture(tex,uv+px*vec2(1,1)).rgb)*2.0;
  o = vec4(s/12.0,1.0); }
"""
FS_FINAL = """
#version 410
in vec2 uv; out vec4 o;
uniform sampler2D scene; uniform sampler2D bloom; uniform float bloomK; uniform float exposure; uniform float time; uniform float fade; uniform vec2 res;
vec3 aces(vec3 x){ return clamp((x*(2.51*x+0.03))/(x*(2.43*x+0.59)+0.14),0.0,1.0); }
float hash(vec2 p){ p=fract(p*vec2(443.897,441.423)); p+=dot(p,p.yx+19.19); return fract((p.x+p.y)*p.x); }
void main(){
  vec2 d = uv-0.5; float r2 = dot(d,d);
  vec2 ca = d*r2*0.006;
  vec3 c = vec3(texture(scene,uv+ca).r, texture(scene,uv).g, texture(scene,uv-ca).b);
  vec3 b = vec3(texture(bloom,uv+ca).r, texture(bloom,uv).g, texture(bloom,uv-ca).b);
  c += b*bloomK;
  c *= exposure*(1.0-0.16*r2);
  c = aces(c);
  c = pow(c, vec3(1.0/2.2));
  float g = hash(uv*res + fract(time)*917.0) - 0.5;
  c += g*0.016;
  o = vec4(c*fade,1.0);
}
"""


class Renderer:
    def __init__(self, w=1920, h=1080, max_pts=80000):
        self.w, self.h = w, h
        self.ctx = ctx = moderngl.create_standalone_context()
        P = lambda fs, vs=VS_FULL: ctx.program(vertex_shader=vs, fragment_shader=fs)
        self.p_bg, self.p_copy, self.p_comp = P(FS_BG), P(FS_COPY), P(FS_COMP)
        self.p_trail = P(FS_TRAIL)
        self.p_bright, self.p_down, self.p_up, self.p_final = P(FS_BRIGHT), P(FS_DOWN), P(FS_UP), P(FS_FINAL)
        self.p_pt = P(FS_PT, VS_PT)
        self.quad = {id(p): ctx.vertex_array(p, []) for p in
                     (self.p_bg, self.p_copy, self.p_comp, self.p_trail, self.p_bright, self.p_down, self.p_up, self.p_final)}
        self.max_pts = max_pts
        self.vbo = ctx.buffer(reserve=max_pts * 24)
        self.vao_pt = ctx.vertex_array(self.p_pt, [(self.vbo, "3f 3f/i", "ip", "ic")])

        def tex(w_, h_, comps=4, dtype="f2"):
            t = ctx.texture((w_, h_), comps, dtype=dtype)
            t.filter = (moderngl.LINEAR, moderngl.LINEAR); t.repeat_x = t.repeat_y = False
            return t
        self.t_bg = tex(w, h); self.f_bg = ctx.framebuffer([self.t_bg])
        self.t_pt = [tex(w, h), tex(w, h)]; self.f_pt = [ctx.framebuffer([t]) for t in self.t_pt]; self.pi = 0
        self.t_fresh = tex(w, h); self.f_fresh = ctx.framebuffer([self.t_fresh])
        self.t_scene = tex(w, h); self.f_scene = ctx.framebuffer([self.t_scene])
        self.t_ui = tex(w, h, 4, "f1"); self.t_glow = tex(w, h, 4, "f1")
        self.mips = []
        mw, mh = w // 2, h // 2
        for i in range(6):
            t = tex(mw, mh); self.mips.append((t, ctx.framebuffer([t]), mw, mh)); mw //= 2; mh //= 2
        self.t_out = ctx.texture((w, h), 3); self.f_out = ctx.framebuffer([self.t_out])
        for f in self.f_pt:
            f.clear(0, 0, 0, 1)

    def _draw(self, prog, fbo, **u):
        fbo.use(); self.ctx.viewport = (0, 0, fbo.width, fbo.height)
        unit = 0
        for k, v in u.items():
            if isinstance(v, moderngl.Texture):
                v.use(unit); prog[k].value = unit; unit += 1
            elif k in prog:
                prog[k].value = v
        self.quad[id(prog)].render(moderngl.TRIANGLES, vertices=3)

    def reset_trails(self):
        for f in self.f_pt:
            f.clear(0, 0, 0, 1)

    def frame(self, t, pts, ui_rgba, glow_rgba, bg, trail=0.0, fade=1.0, bloom=0.62, exposure=1.2,
              glow_gain=2.6, pt_gain=1.0):
        """pts: float32 [N,6] x,y,size,r,g,b (pixels, HDR). ui/glow: uint8 [H,W,4] premultiplied sRGB."""
        ctx, w, h = self.ctx, self.w, self.h
        ctx.disable(moderngl.BLEND)
        self._draw(self.p_bg, self.f_bg, time=float(t), colA=tuple(bg["a"]), colB=tuple(bg["b"]),
                   energy=float(bg.get("e", 1.0)), res=(w, h), focus=tuple(bg.get("focus", (0.0, 0.0))))
        prev, cur = self.pi, 1 - self.pi
        self.f_fresh.use(); self.f_fresh.clear(0, 0, 0, 1); ctx.viewport = (0, 0, w, h)
        n = min(len(pts), self.max_pts)
        if n:
            self.vbo.write(np.ascontiguousarray(pts[:n], dtype="f4").tobytes())
            ctx.enable(moderngl.BLEND); ctx.blend_func = (moderngl.ONE, moderngl.ONE)
            self.p_pt["res"].value = (w, h)
            self.vao_pt.render(moderngl.TRIANGLE_STRIP, vertices=4, instances=n)
            ctx.disable(moderngl.BLEND)
        self._draw(self.p_trail, self.f_pt[cur], prev=self.t_pt[prev], fresh=self.t_fresh, k=float(trail))
        self.pi = cur
        self.t_ui.write(ui_rgba.tobytes()); self.t_glow.write(glow_rgba.tobytes())
        self._draw(self.p_comp, self.f_scene, bg=self.t_bg, pt=self.t_pt[cur], glow=self.t_glow, ui=self.t_ui,
                   glowGain=float(glow_gain), uiGain=0.86, ptGain=float(pt_gain))
        self._draw(self.p_bright, self.mips[0][1], tex=self.t_scene, thr=1.25)
        for i in range(1, len(self.mips)):
            pt_, _, pw, ph = self.mips[i - 1]
            self._draw(self.p_down, self.mips[i][1], tex=pt_, px=(1.0 / pw, 1.0 / ph))
        ctx.enable(moderngl.BLEND); ctx.blend_func = (moderngl.ONE, moderngl.ONE)
        for i in range(len(self.mips) - 1, 0, -1):
            st, _, sw, sh = self.mips[i]
            self._draw(self.p_up, self.mips[i - 1][1], tex=st, px=(1.0 / sw, 1.0 / sh))
        ctx.disable(moderngl.BLEND)
        self._draw(self.p_final, self.f_out, scene=self.t_scene, bloom=self.mips[0][0], bloomK=float(bloom),
                   exposure=float(exposure), time=float(t), fade=float(fade), res=(w, h))
        return self.f_out.read(components=3)
