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

float hash21(vec2 p){
  p = fract(p * vec2(127.1, 311.7));
  p += dot(p, p + 34.23);
  return fract(p.x * p.y);
}

void main(){
  // Screen-space ray pointing straight down a continuous 3D perspective corridor
  vec2 p = (uv - 0.5) * vec2(res.x / res.y, 1.0);
  // Subtle camera running bounce synced to 128 BPM (2.1333 beats/sec)
  float beat = time * (128.0 / 60.0);
  float bob = abs(sin(beat * 3.14159265)) * 0.018 * clamp(energy, 0.4, 1.4);
  float sway = sin(beat * 1.5707963) * 0.014;
  vec3 ro = vec3(sway, -0.05 + bob, time * (4.2 + 1.8 * max(0.0, energy - 1.0)));
  vec3 rd = normalize(vec3(p.x, -p.y + 0.04, 1.25));

  // Corridor half-width & floor/ceiling heights
  float W = 1.95;
  float YF = -1.05;
  float YC = 1.18;

  // Ray-box intersection with infinite corridor along +Z
  float tx = (rd.x > 0.0) ? (W - ro.x) / max(rd.x, 1e-4) : (-W - ro.x) / min(rd.x, -1e-4);
  float ty = (rd.y > 0.0) ? (YC - ro.y) / max(rd.y, 1e-4) : (YF - ro.y) / min(rd.y, -1e-4);
  float tHit = min(tx, ty);
  bool isWall = (tx < ty);
  bool isFloor = (!isWall && rd.y < 0.0);

  vec3 hit = ro + rd * tHit;
  float depth = hit.z - ro.z;
  float pulse = 0.5 + 0.5 * pow(0.5 + 0.5 * sin(beat * 6.2831853), 2.0);

  vec3 col = vec3(0.0);

  if (isFloor) {
    // Sleek glossy dark reflective dance-floor planks rushing toward camera
    float gx = hit.x * 3.2;
    float gz = hit.z * 0.85;
    float plank = smoothstep(0.02, 0.06, abs(fract(gx) - 0.5)) * smoothstep(0.01, 0.04, abs(fract(gz) - 0.5));
    float grain = 0.92 + 0.08 * sin(hit.x * 48.0 + hash21(floor(vec2(gx, gz))) * 12.0);
    vec3 baseFloor = vec3(0.018, 0.015, 0.028) * (0.75 + 0.25 * plank) * grain;

    // Reflections of glowing purple/cyan walls + neon lane guide strips
    float wallRefl = smoothstep(0.5, 1.9, abs(hit.x));
    baseFloor += mix(colA, colB, 0.5 + 0.5 * sin(hit.z * 0.6)) * wallRefl * 0.14;
    float laneL = exp(-pow((hit.x + 1.05) * 14.0, 2.0));
    float laneR = exp(-pow((hit.x - 1.05) * 14.0, 2.0));
    float dash = smoothstep(0.2, 0.5, fract(hit.z * 0.35));
    baseFloor += (colA * 0.30 + vec3(0.08, 0.25, 0.45)) * (laneL + laneR) * (0.25 + 0.35 * dash);

    // Warm stage spotlight pool on center floor where Little Sprout runs
    float spot = exp(-hit.x * hit.x * 1.1) * exp(-pow((depth - 3.6) * 0.32, 2.0));
    baseFloor += vec3(0.08, 0.09, 0.14) * spot * (0.85 + 0.25 * pulse);
    col = baseFloor;
  } else {
    // 3D padded neon-colorful studio blocks on Left Wall, Right Wall & Ceiling (Danny Go! style!)
    vec2 tc = isWall ? vec2(hit.z * 0.72, hit.y * 1.35) : vec2(hit.x * 1.15, hit.z * 0.65);
    vec2 cell = floor(tc);
    vec2 f = fract(tc);

    // Soft rounded 3D cushion bevel per block
    vec2 d = min(f, 1.0 - f);
    float bevel = smoothstep(0.0, 0.14, min(d.x, d.y));
    float cushion = 0.62 + 0.38 * sin(f.x * 3.14159) * sin(f.y * 3.14159);

    float h1 = hash21(cell);
    float h2 = hash21(cell + 19.3);

    // Rich deep Danny Go! studio palette blended with current chapter accent
    vec3 cPurp = vec3(0.16, 0.02, 0.26);
    vec3 cMag  = vec3(0.38, 0.03, 0.22);
    vec3 cTeal = vec3(0.02, 0.14, 0.32);
    vec3 cInd  = vec3(0.06, 0.05, 0.22);
    vec3 tileCol = (h1 < 0.32) ? cPurp : (h1 < 0.60) ? cMag : (h1 < 0.84) ? cTeal : cInd;
    tileCol = mix(tileCol, colA * 0.35, 0.22) + colB * (0.04 * h2);

    // Top-down directional studio lighting + rhythmic beat glow on random accent tiles
    float lit = isWall ? (0.72 + 0.38 * (hit.y + 1.0) * 0.5) : 0.68;
    float accentBeat = step(0.84, h2) * pulse * 0.22;
    col = tileCol * bevel * cushion * lit + (colA + vec3(0.12, 0.06, 0.18)) * accentBeat * bevel;

    // Corner ambient occlusion where walls meet floor/ceiling
    float ao = smoothstep(0.0, 0.28, abs(hit.y - YF)) * smoothstep(0.0, 0.25, abs(hit.y - YC));
    col *= (0.40 + 0.60 * ao);
  }

  // Deep dramatic distance fog toward glowing vanishing point
  float fog = 1.0 - exp(-depth * 0.105);
  vec3 fogCol = mix(vec3(0.015, 0.010, 0.045), colA * 0.14 + vec3(0.02, 0.015, 0.06), 0.45);
  col = mix(col, fogCol, clamp(fog, 0.0, 0.96));

  // Soft glowing core at vanishing point
  float vp = exp(-dot(p, p) * 8.5);
  col += (colA * 0.16 + vec3(0.08, 0.04, 0.16)) * vp * (0.65 + 0.35 * pulse);

  o = vec4(max(col, 0.0), 1.0);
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
