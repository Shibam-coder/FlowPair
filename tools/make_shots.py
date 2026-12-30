#!/usr/bin/env python3
"""Generate faithful SVG screenshots of the FlowPair app for the README.

No browser is required. Each SVG reproduces the real design tokens and the
actual chart data so the README shows authentic representations of the app.
GitHub renders these SVGs natively and crisply. Output: media/shot-*.svg
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / 'media'
OUT.mkdir(exist_ok=True)

# ---- design tokens (mirror style.css) ----
INK      = "#0a0f0e"
INK2     = "#0e1513"
INK3     = "#121a17"
LINE     = "#1e2a25"
LINE2    = "#2a3833"
TEXT     = "#ebf1ed"
MUTED    = "#97a8a1"
FAINT    = "#617169"
SIGNAL   = "#ff8a3d"
DATA     = "#37d6c4"
HOLD     = "#ff6b5e"
OK       = "#5fd98a"
GRID     = "#16221e"
CAR_FILL = "#13201c"

F_DISPLAY = "'Space Grotesk', ui-sans-serif, system-ui, sans-serif"
F_BODY    = "'Hanken Grotesk', ui-sans-serif, system-ui, sans-serif"
F_MONO    = "'Space Mono', ui-monospace, SFMono-Regular, Menlo, monospace"

parts = []
def w(s=""): parts.append(s)
def esc(s): return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
def txt(x,y,s,fill=TEXT,size=14,family=F_BODY,weight=400,anchor="start",ls=0):
    lsp = f' letter-spacing="{ls}"' if ls else ""
    w(f'<text x="{x}" y="{y}" fill="{fill}" font-family="{family}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}"{lsp}>{esc(s)}</text>')
def rect(x,y,w_,h_,fill=INK2,stroke=None,sw=1,rx=4):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    w(f'<rect x="{x}" y="{y}" width="{w_}" height="{h_}" fill="{fill}" rx="{rx}"{st}/>')
def line(x1,y1,x2,y2,stroke=LINE,sw=1,dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    w(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
def browser_chrome(W):
    # subtle browser top bar so it reads as a screenshot
    rect(0,0,W,44,INK2,LINE,1,0)
    for i,c in enumerate(["#ff5f57","#febc2e","#28c840"]):
        w(f'<circle cx="{22+i*18}" cy="22" r="5" fill="{c}"/>')
    rect(120,11,W-120,22,INK,"#202b26",1,10)
    txt((W+120)/2,26,"flowpair · drag evidence bench",FAINT,11,F_MONO,400,"middle")

def header(W):
    line(0,44,W,44,LINE,1)
    w('<rect x="0" y="44" width="%d" height="56" fill="%s"/>' % (W, INK))
    txt(40,76,"≋",SIGNAL,22,F_DISPLAY,700)
    txt(68,78,"FlowPair",TEXT,20,F_DISPLAY,700)
    txt(150,79,"/ drag evidence bench",FAINT,11,F_MONO,400)
    txt(W-40,78,"●  local · no account · offline",MUTED,11,F_MONO,400,"end")
    line(0,100,W,100,LINE,1)

def caption(x,y,s):
    w(f'<rect x="{x}" y="{y-10}" width="18" height="2" fill="{SIGNAL}" rx="2"/>')
    txt(x+30,y,s,MUTED,13,F_DISPLAY,500)

def chip(x,y,k,v,vcolor=TEXT,w_=150,h=54):
    rect(x,y,w_,h,INK2,LINE2,1,6)
    txt(x+14,y+20,k,FAINT,9,F_MONO,400,0,1)
    txt(x+14,y+42,v,vcolor,18,F_MONO,700)

# chart data for the speed-trap case (matches trap.csv / viz.js)
RAW = [7.75,8.02,7.56,7.66,7.75,7.66,7.93,7.56]
CD  = [-0.10,0.20,-0.30,-0.20,-0.10,-0.20,0.10,-0.30]
PAIRS = ["P01","P02","P03","P04","P05","P06","P07","P08"]
TARGET = 2.0

# ============================================================ shot 1: hero
def shot_hero():
    W,H = 1280,880
    w(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
    rect(0,0,W,H,INK)
    browser_chrome(W)
    # hero background
    hero_top = 100
    rect(0,hero_top,W,H-hero_top,INK)
    # wind-tunnel scene on the right
    sx,sy,sw,sh = 700,hero_top,W-700,H-hero_top
    rect(sx,sy,sw,sh,"#070b0a")
    # grid
    for gx in range(sx, sx+sw, 30):
        line(gx,sy,gx,sy+sh,GRID,0.6)
    for gy in range(sy, sy+sh, 30):
        line(sx,gy,sx+sw,gy,GRID,0.6)
    # tunnel walls
    w('<path d="M%d %d C %d %d, %d %d, %d %d" fill="none" stroke="#223029" stroke-width="2"/>' % (sx,sy+60, sx+sw*0.3,sy+45, sx+sw*0.7,sy+45, sx+sw,sy+60))
    # streamlines (static flow)
    for i,(yy,col,op) in enumerate([(170,DATA,.9),(220,"#5fd0c2",.6),(135,"#2a9c8d",.5),(270,DATA,.4)]):
        w('<path d="M%d %d C %d %d, %d %d, %d %d" fill="none" stroke="%s" stroke-width="1.4" stroke-linecap="round" stroke-dasharray="16 13" opacity="%s"/>'
          % (sx-20, sy+yy, sx+sw*0.3, sy+yy-12, sx+sw*0.7, sy+yy+12, sx+sw+20, sy+yy, col, op))
    # arrows
    for ax in [sx+30, sx+sw-70]:
        w('<path d="M%d %d l26 -9 l0 18 z" fill="%s" opacity=".8"/>' % (ax, sy+150, SIGNAL))
    # model car
    cx, cy = sx+sw*0.5-90, sy+sh-150
    w('<g transform="translate(%d %d)">' % (cx,cy))
    w('<path d="M2 100 L40 74 Q60 66 84 64 L150 62 Q186 61 206 76 L248 84 Q262 86 264 100 Z" fill="%s" stroke="#2f4a42" stroke-width="1.4"/>' % CAR_FILL)
    w('<path d="M86 68 L120 64 Q140 63 156 67 L180 74 Z" fill="#1d332d" stroke="#37d6c455" stroke-width="1"/>')
    w('<circle cx="78" cy="104" r="22" fill="#0c1512" stroke="#3a5248" stroke-width="1.4"/>')
    w('<circle cx="206" cy="104" r="22" fill="#0c1512" stroke="#3a5248" stroke-width="1.4"/>')
    w('<circle cx="78" cy="104" r="8" fill="#22372f"/>')
    w('<circle cx="206" cy="104" r="8" fill="#22372f"/>')
    w('</g>')
    txt(sx+24, sy+40, "▲ flow", FAINT, 10, F_MONO, 400, 0, 1.4)
    txt(sx+sw-24, sy+40, "test section", FAINT, 10, F_MONO, 400, "end", 1.4)
    txt(sx+24, sy+sh-20, "model · 1:0 scale", FAINT, 10, F_MONO, 400, 0, 1.4)
    # left text column
    lx = 64
    txt(lx, 178, "experimental aerodynamics · model cars", DATA, 12, F_DISPLAY, 500, 0, 1.4)
    w('<rect x="%d" y="196" width="26" height="1" fill="%s"/>' % (lx-30, DATA))
    txt(lx, 286, "Less drag,", TEXT, 60, F_DISPLAY, 700)
    w('<text x="%d" y="356" fill="%s" font-family="%s" font-size="60" font-weight="700">or just <tspan fill="%s">less speed?</tspan></text>' % (lx, TEXT, F_DISPLAY, SIGNAL))
    txt(lx, 408, "A paired-run workbench for student wind-tunnel teams. Normalize force for airspeed", MUTED, 15, F_BODY, 400)
    txt(lx, 432, "and density, trace every decision to two measurements, and hand an AI reviewer", MUTED, 15, F_BODY, 400)
    txt(lx, 456, "only the evidence it can actually support.", MUTED, 15, F_BODY, 400)
    # actions
    rect(lx, 500, 200, 46, SIGNAL, None, 0, 5); txt(lx+18, 527, "▶  Load the speed-trap case", "#1a0d04", 14, F_BODY, 600)
    rect(lx+214, 500, 150, 46, INK3, LINE2, 1, 5); txt(lx+232, 527, "Import your CSV", TEXT, 14, F_BODY, 600)
    # readout chips
    chip(lx, 580, "force saving", "+7.70%", SIGNAL)
    chip(lx+162, 580, "drag-area saving", "−0.15%", DATA)
    chip(lx+324, 580, "verdict", "below target", MUTED, 150)
    line(0,H-1,W,H-1,LINE,1)
    w('</svg>')

# ============================================================ shot 2: readout + ledger
def shot_readout():
    W,H = 1280,1180
    w(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
    rect(0,0,W,H,INK)
    browser_chrome(W); header(W)
    M = 64
    # ---- bench ----
    y = 140
    caption(M,y,"set up the test"); y += 40
    # case cards
    cw, ch, gap = 360, 96, 20
    cases = [("CASE 01","The speed trap","Force looks 7.7% better, but airspeed dropped. The gain vanishes.",True),
             ("CASE 02","A repeatable change","Matched sessions with a real design effect. Eight pairs clear 2%.",False),
             ("CASE 03","Four held pairs","Speed mismatch, changed rig, missing row, bad tare. Audit the exclusions.",False)]
    for i,(cid,ct,cd,active) in enumerate(cases):
        x = M + i*(cw+gap)
        bg = "#1a1209" if active else INK2
        brd = SIGNAL if active else LINE
        rect(x,y,cw,ch,bg,brd,1,8)
        txt(x+16,y+24,cid, FAINT if not active else SIGNAL, 9, F_MONO, 400, 0, 1)
        txt(x+16,y+48,ct, TEXT, 15, F_DISPLAY, 600)
        txt(x+16,y+72,cd, MUTED, 11, F_BODY, 400)
        if active:
            w('<circle cx="%d" cy="%d" r="9" fill="%s"/>' % (x+cw-20, y+20, SIGNAL))
            txt(x+cw-20, y+24.5, "✓", "#1a0d04", 11, F_BODY, 700, "middle")
    y += ch + 28
    # controls row
    rect(M+430, y, 92, 42, INK3, LINE2, 1, 5); txt(M+448, y+26, "2", TEXT, 15, F_MONO, 700)
    txt(M+540, y+26, "Practical target (%)", MUTED, 12, F_BODY, 500)
    rect(M+540, y, 150, 42, INK3, LINE2, 1, 5); txt(M+558, y+26, "2.0", TEXT, 14, F_MONO, 400)
    rect(M+720, y, 120, 42, SIGNAL, None, 0, 5); txt(M+738, y+26, "Load case", "#1a0d04", 13, F_BODY, 600)
    rect(M+852, y, 120, 42, INK3, LINE2, 1, 5); txt(M+870, y+26, "Import CSV", TEXT, 13, F_BODY, 600)
    y += 70
    # ---- readout ----
    caption(M,y,"the readout"); y += 44
    txt(M, y+8, "Evidence below target", TEXT, 30, F_DISPLAY, 700); y += 40
    rect(M+360, y-22, 130, 30, "#ff8a3d1a", "#ff8a3d55", 1, 999); txt(M+425, y-2, "below target", SIGNAL, 11, F_MONO, 400, "middle")
    y += 24
    metrics = [("raw force saving","+7.70%",SIGNAL,"Tare-corrected, no speed normalization"),
               ("drag-area saving","−0.15%",DATA,"Median of paired changes"),
               ("sign-test p","0.0078",TEXT,"Two-sided exact, vs the target")]
    mw, mh, mgap = 356, 96, 16
    for i,(k,v,vc,u) in enumerate(metrics):
        x = M + i*(mw+mgap)
        rect(x,y,mw,mh,INK3,LINE,1,8)
        w('<rect x="%d" y="%d" width="3" height="%d" fill="%s"/>' % (x,y+12,mh-24, vc))
        txt(x+18,y+28,k,FAINT,10,F_MONO,400,0,1)
        txt(x+18,y+58,v,vc,30,F_MONO,700)
        txt(x+18,y+78,u,MUTED,11,F_BODY,400)
    y += mh + 20
    txt(M, y, "The force reading alone flatters the change. Accounting for airspeed and density puts the median", MUTED, 13, F_BODY, 400)
    txt(M, y+20, "below the target. 0 above, 8 below and 0 tied at the 2% target.", MUTED, 13, F_BODY, 400)
    y += 44
    rect(M, y, 150, 40, INK3, LINE2, 1, 5); txt(M+18, y+25, "Download brief", TEXT, 13, F_BODY, 600)
    rect(M+162, y, 150, 40, INK3, LINE2, 1, 5); txt(M+180, y+25, "Export JSON", TEXT, 13, F_BODY, 600)
    rect(M+324, y, 170, 40, "#5fd98a14", "#5fd98a44", 1, 999); txt(M+342, y+25, "8 accepted / 0 held", OK, 11, F_MONO, 400)
    y += 64
    # ---- ledger ----
    rect(M, y, W-2*M, 360, INK2, LINE, 1, 8)
    txt(M+20, y+22, "Run ledger · drag area in m² · positive saving = less drag area", FAINT, 10, F_MONO, 400, 0, .6)
    line(M, y+38, W-M, y+38, LINE2, 1)
    cols = [("pair / rows",M+20),("base CdA",M+360),("change CdA",M+500),("saving",M+640),("decision",M+800)]
    for h_,cx in cols: txt(cx, y+58, h_, FAINT, 10, F_MONO, 400, 0, .8)
    line(M, y+66, W-M, y+66, LINE2, 1)
    rows = [("P01","2, 3","0.01300","0.01301","+0.00%","accepted"),
            ("P02","4, 5","0.01301","0.01299","+0.20%","accepted"),
            ("P03","6, 7","0.01301","0.01304","−0.30%","accepted"),
            ("P04","8, 9","0.01301","0.01302","−0.20%","accepted"),
            ("P05","10, 11","0.01300","0.01301","+0.00%","accepted"),
            ("P06","12, 13","0.01301","0.01302","−0.20%","accepted"),
            ("P07","14, 15","0.01301","0.01300","+0.10%","accepted"),
            ("P08","16, 17","0.01301","0.01304","−0.30%","accepted")]
    ry = y+92
    for r in rows:
        sav = r[4]
        sc = DATA if sav.startswith("+") else HOLD
        txt(M+20, ry, r[0], TEXT, 12, F_MONO, 700)
        txt(M+130, ry, r[1], FAINT, 11, F_MONO, 400)
        txt(M+360, ry, r[2], MUTED, 12, F_MONO, 400)
        txt(M+500, ry, r[3], MUTED, 12, F_MONO, 400)
        txt(M+640, ry, sav, sc, 12, F_MONO, 700)
        if r[5]=="accepted":
            rect(M+800, ry-14, 86, 22, "#5fd98a12", "#5fd98a44", 1, 4); txt(M+843, ry, "accepted", OK, 10, F_MONO, 400, "middle")
        ry += 32
        line(M, ry-8, W-M, ry-8, LINE, 0.7)
    line(0,H-1,W,H-1,LINE,1)
    w('</svg>')

# ============================================================ shot 3: chart
def shot_chart():
    W,H = 1280,780
    w(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
    rect(0,0,W,H,INK)
    browser_chrome(W); header(W)
    M = 64
    caption(M,140,"see the trap")
    txt(M, 178, "Each pair gets two bars. The warm bar is the force-only saving you would quote from a spreadsheet;", MUTED, 14, F_BODY, 400)
    txt(M, 200, "the cool bar is the drag-area saving after normalizing for airspeed and density. Where the warm bar stands", MUTED, 14, F_BODY, 400)
    txt(M, 222, "tall and the cool bar sits at zero, the speed — not the design — did the work.", MUTED, 14, F_BODY, 400)
    # chart panel
    px,py,pw,ph = M, 262, W-2*M, 440
    rect(px,py,pw,ph,INK2,LINE,1,8)
    # legend
    w('<rect x="%d" y="%d" width="11" height="11" rx="3" fill="%s"/>' % (px+24, py+24, SIGNAL))
    txt(px+42, py+34, "force-only saving", MUTED, 12, F_BODY, 400)
    w('<rect x="%d" y="%d" width="11" height="11" rx="3" fill="%s"/>' % (px+230, py+24, DATA))
    txt(px+248, py+34, "drag-area saving", MUTED, 12, F_BODY, 400)
    w('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="2" stroke-dasharray="5 5"/>' % (px+430, py+29, px+446, py+29, MUTED))
    txt(px+454, py+34, "practical target", MUTED, 12, F_BODY, 400)
    # plot area
    ox, oy = px+56, py+70
    ow, oh = pw-80, ph-120
    ylo, yhi = -2, 9
    def Y(v): return oy + (yhi-v)/(yhi-ylo)*oh
    # grid + y ticks
    for t in [-2,0,2,4,6,8]:
        yy=Y(t)
        line(ox,yy,ox+ow,yy,LINE,1)
        txt(ox-10, yy+3, f"{t:+d}%", FAINT, 10, F_MONO, 400, "end")
    line(ox, Y(0), ox+ow, Y(0), LINE2, 1.4)
    # target line
    line(ox, Y(TARGET), ox+ow, Y(TARGET), MUTED, 1.4, "5 5")
    txt(ox+ow-2, Y(TARGET)-6, "target 2%", FAINT, 10, F_MONO, 400, "end")
    # bars
    slot = ow/len(PAIRS)
    bw = 13
    for i,p in enumerate(PAIRS):
        cx = ox + slot*i + slot/2
        # raw
        by = Y(RAW[i]); bh = abs(Y(0)-by)
        rect(cx-bw-1.5, min(by,Y(0)), bw, bh, SIGNAL, None, 0, 2)
        # cd
        cy = Y(CD[i]); ch = abs(Y(0)-cy)
        rect(cx+1.5, min(cy,Y(0)), bw, ch, DATA, None, 0, 2)
        txt(cx, oy+oh+18, p, MUTED, 10, F_MONO, 400, "middle")
    # x axis
    line(ox, oy+oh, ox+ow, oy+oh, LINE2, 1)
    txt(px+24, py+ph-16, "pair", FAINT, 10, F_MONO, 400, 0, .8)
    line(0,H-1,W,H-1,LINE,1)
    w('</svg>')

# ============================================================ shot 4: review desk
def shot_review():
    W,H = 1280,860
    w(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
    rect(0,0,W,H,INK)
    browser_chrome(W); header(W)
    M = 64
    caption(M,140,"ai review desk")
    txt(M, 184, "A second reading, on a rail.", TEXT, 32, F_DISPLAY, 700)
    # two panels
    pw, ph, gap = (W-2*M-24)/2, 470, 24
    # left panel — triage
    x = M
    rect(x, 230, pw, ph, INK2, LINE, 1, 8)
    txt(x+24, 258, "lab-note triage · runs on this device", DATA, 10, F_MONO, 400, 0, .8)
    txt(x+24, 284, "Classify a bench note", TEXT, 17, F_DISPLAY, 600)
    txt(x+24, 308, "Pick a pair and enter a short English observation from the bench. A small local classifier", MUTED, 12, F_BODY, 400)
    txt(x+24, 328, "suggests what to check — or abstains. A note never changes a measurement or a verdict.", MUTED, 12, F_BODY, 400)
    rect(x+24, 356, 120, 34, INK3, LINE2, 1, 5); txt(x+38, 377, "Pair", MUTED, 11, F_BODY, 500); txt(x+96, 377, "P01", TEXT, 12, F_MONO, 400)
    rect(x+154, 356, pw-178, 34, INK3, LINE2, 1, 5); txt(x+168, 377, "Observation", MUTED, 11, F_BODY, 500)
    txt(x+168, 396, "The fan speed drifted on the second pass", TEXT, 11, F_MONO, 400)
    rect(x+24, 404, 130, 40, SIGNAL, None, 0, 5); txt(x+42, 428, "Classify note", "#1a0d04", 13, F_BODY, 600)
    rect(x+24, 462, pw-48, 110, "#0c1310", LINE2, 1, 6)
    w('<rect x="%d" y="%d" width="3" height="%d" fill="%s"/>' % (x+24, 468, 104, DATA))
    txt(x+40, 486, "P01 (CSV rows 2, 3) · Suggested: speed ·", TEXT, 12, F_MONO, 400)
    txt(x+40, 506, "Repeat the held pair with matched airspeeds.", TEXT, 12, F_MONO, 400)
    txt(x+40, 526, "CSV gate independently flags this same category.", DATA, 12, F_MONO, 400)
    # right panel — model review
    x = M + pw + gap
    rect(x, 230, pw, ph, INK2, LINE, 1, 8)
    txt(x+24, 258, "optional · external or local model", DATA, 10, F_MONO, 400, 0, .8)
    txt(x+24, 284, "Ask a model for one next check", TEXT, 17, F_DISPLAY, 600)
    txt(x+24, 308, "Download a prompt for your preferred model. It chooses one allowed action and cites a run.", MUTED, 12, F_BODY, 400)
    txt(x+24, 328, "Paste its reply below; the bench rejects any citation the evidence cannot support.", MUTED, 12, F_BODY, 400)
    rect(x+24, 356, 150, 40, INK3, LINE2, 1, 5); txt(x+42, 380, "Download AI prompt", TEXT, 12, F_BODY, 600)
    rect(x+184, 356, 110, 40, INK3, LINE2, 1, 5); txt(x+198, 380, "Example reply", TEXT, 12, F_BODY, 600)
    txt(x+24, 414, "Review JSON", MUTED, 11, F_BODY, 500)
    rect(x+24, 424, pw-48, 44, "#0c1310", LINE2, 1, 5)
    txt(x+36, 442, '{"id":"speed","ref":"P01"}', TEXT, 11, F_MONO, 400)
    txt(x+36, 458, '{"id":"speed","ref":"P01"}', FAINT, 10, F_MONO, 400)
    rect(x+24, 480, 130, 40, SIGNAL, None, 0, 5); txt(x+42, 504, "Check reply", "#1a0d04", 13, F_BODY, 600)
    txt(x+24, 548, "Verified route: P01 · Repeat the held pair with matched airspeeds.", OK, 12, F_MONO, 600)
    txt(x+24, 568, "The numerical outcome is immutable — the model proposed, the data decided.", MUTED, 11, F_BODY, 400)
    line(0,H-1,W,H-1,LINE,1)
    w('</svg>')

# ============================================================ architecture flow
def arch_flow():
    W,H = 1200, 860
    w(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
    rect(0,0,W,H,INK)
    # title
    w('<rect x="60" y="40" width="18" height="2" fill="%s" rx="2"/>' % SIGNAL)
    txt(90, 52, "FlowPair · architecture flow", TEXT, 22, F_DISPLAY, 700)
    txt(60, 78, "One deterministic engine, three consumers. The numerical core never calls a model; AI sits on a rail beside it.", MUTED, 13, F_BODY, 400)

    def box(x,y,w_,h_,title,sub=None,fill=INK2,stroke=LINE2,tcol=TEXT,accent=None):
        rect(x,y,w_,h_,fill,stroke,1,8)
        if accent:
            w('<rect x="%d" y="%d" width="3" height="%d" fill="%s" rx="2"/>' % (x+1, y+12, h_-24, accent))
        txt(x+22, y+30, title, tcol, 14, F_DISPLAY, 600)
        if sub:
            for i,s in enumerate(sub):
                txt(x+22, y+52+i*20, s, MUTED, 11, F_BODY, 400)
    def arrow(x1,y1,x2,y2):
        w('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1.6"/>' % (x1,y1,x2,y2,LINE2))
        w('<path d="M%d %d l-5 -7 l10 0 z" fill="%s"/>' % (x2,y2,LINE2))

    # input
    box(400, 110, 400, 56, "CSV source", ["paste · import file · synthetic sample"], INK3, LINE2, TEXT, SIGNAL)
    arrow(600, 166, 600, 200)
    # parse
    box(400, 200, 400, 56, "core.js · parseCSV()", ["strict header · SI units · bounds · 120 rows / 60 pairs"])
    arrow(600, 256, 600, 290)
    # analyze (engine)
    box(300, 290, 600, 96, "core.js · analyze()  —  the deterministic engine")
    for i,s in enumerate(["tare-correct   →   CdA = 2D / (ρv²)   →   hold-gate (pairing · setup · speed · tare)   →   exact sign-test (p)"]):
        txt(322, 340, s, DATA, 12, F_MONO, 400)
    txt(322, 370, "paired savings · median · raw comparator · verdict", MUTED, 11, F_BODY, 400)
    arrow(600, 386, 600, 420)
    # report
    box(440, 420, 320, 56, "report object", ["verdict · pairs · accepted · held · p · medianSaving"], INK3, LINE2, TEXT, DATA)

    # three branches
    branches = [
        (40, 540, 360, 180, "Browser UI", SIGNAL,
         ["index.html · ui.js · viz.js", "animated wind-tunnel hero + live readout",
          "instrument metrics + run ledger", "paired-saving comparison chart"]),
        (420, 540, 360, 180, "AI Review Desk", DATA,
         ["on-device triage (FlowTriage)", "railed model review",
          "prompt → JSON → gate", "notes never change the verdict"]),
        (800, 540, 360, 180, "Exports", OK,
         ["evidence brief  ·  .md", "results  ·  .json",
          "review prompt  ·  .txt", "downloads stay on the device"]),
    ]
    for x,y,w_,h_,title,accent,sub in branches:
        arrow(600, 476, x+w_/2, y)
        box(x,y,w_,h_,title,sub,INK2,LINE2,TEXT,accent)

    # cli note
    rect(40, 760, 1120, 64, INK3, LINE, 1, 8)
    w('<rect x="41" y="772" width="3" height="40" fill="%s" rx="2"/>' % FAINT)
    txt(64, 790, "cli.js  reuses the same core.js for Node", TEXT, 13, F_DISPLAY, 600)
    txt(64, 812, "analyse · brief · prompt · review · ollama (loopback-only, 60 s, no redirects)  —  the engine is identical on the command line.", MUTED, 11, F_BODY, 400)
    line(0,H-1,W,H-1,LINE,1)
    w('</svg>')

for fn, name in [(shot_hero,"shot-01-hero"),(shot_readout,"shot-02-readout"),
                 (shot_chart,"shot-03-chart"),(shot_review,"shot-04-review"),
                 (arch_flow,"architecture")]:
    parts.clear(); fn()
    svg = "".join(parts)
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
    print(f"wrote media/{name}.svg ({len(svg)} bytes)")
print("done")
