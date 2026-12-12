// Nine Stories — kinetic Arabic typography built inside EffectCraft (After Effects-style object model).
// Every motion = a real keyframed slider with Bezier temporal ease (editable in the Graph Editor); properties read the sliders via expressions.
var W = 720, H = 1280;
var BZ = { out_expo:[.16,1,.3,1], out_cubic:[.22,1,.36,1], out_back:[.34,1.56,.64,1], in_cubic:[.64,0,.78,0], in_out:[.65,0,.35,1],
           soft:[.45,0,.2,1], whip:[.76,0,.24,1], cam:[.4,0,.2,1], late:[.7,0,.15,1], linear:[.3333,.3333,.6667,.6667] };
var INK = [8/255, 14/255, 20/255];
var comp = app.project.items.addComp("Nine Stories", W, H, 1, DATA.end, 24);
try { comp.frameBlending = true; } catch (e0) {}
function addSlider(L, name) { var e = L.property("Effects").addProperty("Slider Control"); e.name = name; return e.property("Slider"); }
function keyPath(prop, ks) {
  var n = ks.length, i, j;
  for (i = 0; i < n; i++) prop.setValueAtTime(ks[i].t, ks[i].v);
  for (i = 0; i < n; i++) {
    prop.setInterpolationTypeAtKey(i + 1, KeyframeInterpolationType.BEZIER);
    var si = 0, ii = 16.667, so = 0, io = 16.667, b, dt, dv;
    if (i > 0) { b = BZ[ks[i].b]; dt = ks[i].t - ks[i-1].t; dv = ks[i].v - ks[i-1].v; if (dt > 0) { si = (1 - b[3]) / (1 - b[2]) * dv / dt; ii = Math.max(.1, (1 - b[2]) * 100); } }
    if (i < n - 1) { b = BZ[ks[i+1].b]; dt = ks[i+1].t - ks[i].t; dv = ks[i+1].v - ks[i].v; if (dt > 0) { so = b[1] / b[0] * dv / dt; io = Math.max(.1, b[0] * 100); } }
    prop.setTemporalEaseAtKey(i + 1, [new KeyframeEase(si, ii)], [new KeyframeEase(so, io)]);
  }
}
var SS = "function ss(x){x=Math.max(0,Math.min(1,x));return x*x*(3-2*x);}";
var footCache = {};
function foot(path) { if (!footCache[path]) footCache[path] = app.project.importFile(new ImportOptions(File(path))); return footCache[path]; }
function eff(L, name) { return L.property("Effects").addProperty(name); }

// ------------------------------------------------------------------ scenes
var SL = [], i;
for (i = 0; i < DATA.scenes.length; i++) {
  var S = DATA.scenes[i], L = comp.layers.add(foot(S.src)); L.name = "scene_" + i + (S.kind == "image" ? "_still" : "");
  var o = { L: L, S: S, sm: "1", pa: "[0,0]", opa: "100", pre: "" };
  if (S.kind == "clip") {
    L.timeRemapEnabled = true; var tr = L.property("Time Remap"); while (tr.numKeys > 0) tr.removeKey(1);
    tr.setValueAtTime(S.t0, S.s0); tr.setValueAtTime(S.t0 + (S.s1 - S.s0) / S.speed, S.s1);
    tr.setInterpolationTypeAtKey(1, KeyframeInterpolationType.LINEAR); tr.setInterpolationTypeAtKey(2, KeyframeInterpolationType.LINEAR);
    try { L.frameBlendingType = FrameBlendingType.FRAME_MIX; } catch (e1) {}
    keyPath(addSlider(L, "K"), [{ t: S.t0, v: 0 }, { t: S.t1, v: 1, b: "cam" }]);
    o.zexpr = 'var k=effect("K")("Slider");var z=' + S.kb[0] + '+(' + (S.kb[1] - S.kb[0]) + ')*k;var fx=' + S.kb[2][0] + ',fy=' + S.kb[2][1] + ';var fit=1;';
  } else {
    var P = S.path, ks = { Z: [], FX: [], FY: [] }, j;
    for (j = 0; j < P.length; j++) { var tt = S.t0 + P[j][0], bb = (j > 0 ? P[j][4] : "cam"); ks.Z.push({ t: tt, v: P[j][1], b: bb }); ks.FX.push({ t: tt, v: P[j][2], b: bb }); ks.FY.push({ t: tt, v: P[j][3], b: bb }); }
    keyPath(addSlider(L, "Z"), ks.Z); keyPath(addSlider(L, "FX"), ks.FX); keyPath(addSlider(L, "FY"), ks.FY);
    o.zexpr = 'var z=effect("Z")("Slider"),fx=effect("FX")("Slider"),fy=effect("FY")("Slider");var fit=' + (W / 756) + ';';
    var db = eff(L, "Directional Blur"); db.property("Direction").setValue(90);
    db.property("Blur Length").expression = 'var f=effect("FY")("Slider");Math.min(60,90*Math.abs(f.valueAtTime(time)-f.valueAtTime(time-1/24))*24)';
  }
  L.inPoint = S.t0; L.outPoint = S.t1; SL.push(o);
}
// ------------------------------------------------------------------ transitions (B = incoming scene, A = outgoing scene)
function tslide(o, nm, S) { keyPath(addSlider(o.L, nm), [{ t: S.b - S.td / 2, v: 0 }, { t: S.b + S.td / 2, v: 1, b: S.ease }]); }
function blurFx(o, expr) { var g = eff(o.L, "Gaussian Blur"); g.property("Blurriness").expression = o.pre + expr; }
function dirBlur(o, dir, expr) { var g = eff(o.L, "Directional Blur"); g.property("Direction").setValue(dir); g.property("Blur Length").expression = o.pre + expr; }
function iris(o, cx, cy, r, f) { var g = eff(o.L, "Iris Wipe"); g.property("Iris Center").setValue([cx, cy]); g.property("Iris Points").setValue(32); g.property("Feather").setValue(f); g.property("Outer Radius").expression = o.pre + r; }
function lwipe(o, ang, feather, expr) { var g = eff(o.L, "Linear Wipe"); g.property("Wipe Angle").setValue(ang); g.property("Feather").setValue(feather); g.property("Transition Completion").expression = o.pre + expr; }
var flashes = [];
for (i = 1; i < SL.length; i++) {
  var B = SL[i], A = SL[i-1], TS = B.S, kind = TS.trans;
  tslide(B, "TI", TS); tslide(A, "TO", TS);
  B.pre += 'var T=effect("TI")("Slider");' + SS; A.pre += 'var U=effect("TO")("Slider");' + SS;
  if (kind == "bloom") iris(B, 360, 560, "1150*T", 40);
  else if (kind == "iris") { iris(B, 360, 830, "1250*T", 6); B.sm = "(1.1-.1*T)"; }
  else if (kind == "zoom") { A.sm = "(1+.45*U)"; blurFx(A, "10*Math.sin(Math.PI*U)"); B.sm = "(1.35-.35*T)"; blurFx(B, "10*Math.sin(Math.PI*T)"); B.opa = "100*ss((T-.25)/.5)"; }
  else if (kind == "flash") { B.opa = "100*ss((T-.3)/.4)"; flashes.push(TS); }
  else if (kind == "wipe" || kind == "lightwipe") { lwipe(B, 180, kind == "wipe" ? 260 : 220, "100*(1-T)"); B.pa = "[0,90*(1-T)]"; A.pa = "[0,-70*U]"; }
  else if (kind == "blurscale") { B.opa = "100*ss(T)"; B.sm = "(1.07-.07*T)"; blurFx(B, "9*Math.sin(Math.PI*T)"); blurFx(A, "9*Math.sin(Math.PI*U)"); }
  else if (kind == "slice") { lwipe(B, 160, 36, "100*(1-T)"); B.pa = "[60*(1-T),0]"; }
  else if (kind == "whipleft") { A.pa = "[-720*U,0]"; B.pa = "[720*(1-T),0]"; dirBlur(A, 0, "150*Math.pow(Math.sin(Math.PI*U),1.2)"); dirBlur(B, 0, "150*Math.pow(Math.sin(Math.PI*T),1.2)"); }
  else if (kind == "whipup") { A.pa = "[0,-1280*U]"; B.pa = "[0,1280*(1-T)]"; dirBlur(A, 90, "150*Math.pow(Math.sin(Math.PI*U),1.2)"); dirBlur(B, 90, "150*Math.pow(Math.sin(Math.PI*T),1.2)"); }
  else if (kind == "scale") { B.opa = "100*ss(T)"; B.sm = "(1.12-.12*T)"; }
}
for (i = 0; i < SL.length; i++) {
  var q = SL[i], tr2 = q.L.property("Transform");
  var z0 = q.zexpr + q.pre;
  tr2.property("Scale").expression = z0 + 'var m=' + q.sm + ';[100*fit*z*m,100*fit*z*m]';
  tr2.property("Position").expression = z0 + 'var px=360-z*(fx*720-360),py=640-z*(fy*1280-640),lx=(z-1)*360,ly=(z-1)*640;var pa=' + q.pa +
    ';[360+Math.max(-lx,Math.min(lx,px-360))+pa[0],640+Math.max(-ly,Math.min(ly,py-640))+pa[1]]';
  if (q.opa != "100") tr2.property("Opacity").expression = q.pre + q.opa;
}
for (i = 0; i < flashes.length; i++) {   // white flash accent for the "flash" transition
  var F = comp.layers.addSolid([1, 1, 1], "flash_" + i, W, H, 1); var fS = flashes[i];
  F.inPoint = fS.b - fS.td / 2; F.outPoint = fS.b + fS.td / 2;
  keyPath(F.property("Transform").property("Opacity"), [{ t: fS.b - fS.td / 2, v: 0 }, { t: fS.b, v: 46, b: "in_out" }, { t: fS.b + fS.td / 2, v: 0, b: "in_out" }]);
}
// ------------------------------------------------------------------ text: scrims first, then words
var ph, it, n, k;
for (k = 0; k < DATA.phrases.length; k++) {
  ph = DATA.phrases[k]; var hh = ph.bh + 330, y0 = ph.cy - hh / 2;
  var D = comp.layers.addSolid([6/255, 18/255, 26/255], "scrim_" + ph.seg + "_" + ph.pi, W, H, 1);
  var m = D.property("Masks").addProperty("Mask"), sh = new Shape();
  sh.vertices = [[-60, y0], [W + 60, y0], [W + 60, y0 + hh], [-60, y0 + hh]]; sh.closed = true;
  m.property("Mask Path").setValue(sh); m.property("Mask Feather").setValue([0, hh * .42]);
  D.inPoint = ph.tin - .05; D.outPoint = ph.texit + .35;
  keyPath(D.property("Transform").property("Opacity"), [{ t: ph.tin - .02, v: 0 }, { t: ph.tin + .4, v: 44, b: "soft" }, { t: ph.texit, v: 44, b: "linear" }, { t: ph.texit + .3, v: 0, b: "in_cubic" }]);
}
function mkText(str, font, size, fill, stroke) {
  var T = comp.layers.addText("\u200F" + str), p = T.property("Source Text"), td = p.value;
  td.fontSize = size; td.font = font; td.fillColor = fill; td.justification = ParagraphJustification.CENTER_JUSTIFY;
  if (stroke) { td.applyStroke = true; td.strokeColor = INK; td.strokeWidth = stroke; try { td.strokeOverFill = false; } catch (e2) {} } else td.applyStroke = false;
  p.setValue(td); return T;
}
function animText(L, it, ph, idx, nn, under) {
  var role = it.role, key = (role == "key" || role == "emo"), tin = it.t0 - (key ? .05 : .03);
  var dur = key ? .52 : (role == "text" ? .42 : .36), pb = role == "soft" ? "soft" : (role == "text" ? "out_cubic" : "out_back");
  var ts = ph.texit + .03 * (nn - 1 - idx);
  keyPath(addSlider(L, "P"), [{ t: tin, v: 0 }, { t: tin + dur, v: 1, b: pb }]);
  keyPath(addSlider(L, "Q"), [{ t: ts, v: 0 }, { t: ts + .3, v: 1, b: "in_cubic" }]);
  keyPath(addSlider(L, "D"), [{ t: ph.tin, v: 0 }, { t: Math.max(ph.texit, ph.tin + .5), v: 1, b: "in_out" }]);
  L.inPoint = tin - .03; L.outPoint = ts + .35;
  var side = (role == "text" && ph.mode == "side");
  var dx = side ? 42 : 0, dy = role == "soft" ? 14 : (side ? 0 : (ph.mode == "down" && role == "text" ? -.3 : .3) * it.size);
  var pre = 'var p=effect("P")("Slider"),q=effect("Q")("Slider"),d=effect("D")("Slider"),pc=Math.max(0,Math.min(1,p));';
  var tr3 = L.property("Transform");
  tr3.property("Position").expression = pre + '[' + it.cx + '+' + dx + '*(1-pc),' + it.base + '+' + dy + '*(1-pc)-30*q-14*d]';
  var op = key ? "100*Math.min(1,p*5)*(1-q)" : (role == "text" ? "100*Math.min(1,pc*1.7)*(1-q)" : "100*pc*(1-q)");
  tr3.property("Opacity").expression = pre + op + (under ? "*.6" : "");
  if (key) tr3.property("Scale").expression = pre + "var s=100*(1+.16*(1-p))*(1+.035*d);[s,s]";
  if (role == "soft") { var g = eff(L, "Gaussian Blur"); g.property("Blurriness").expression = pre + "5*(1-pc)"; }
  else {
    if (!key) { var ds = eff(L, "Drop Shadow"); ds.property("Shadow Color").setValue([0.03, 0.07, 0.1, 1]); ds.property("Opacity").setValue(60); ds.property("Direction").setValue(180); ds.property("Distance").setValue(3); ds.property("Softness").setValue(9); }
    var lw = eff(L, "Linear Wipe"); lw.property("Wipe Angle").setValue(side ? 90 : (!key && ph.mode == "down" ? 0 : 180)); lw.property("Feather").setValue(3);
    lw.property("Transition Completion").expression = pre + "100*(1-pc)";
  }
  if (under) { var gb = eff(L, "Gaussian Blur"); gb.property("Blurriness").setValue(3); }
}
for (k = 0; k < DATA.phrases.length; k++) {
  ph = DATA.phrases[k]; n = ph.items.length;
  for (var ii = 0; ii < n; ii++) {
    it = ph.items[ii]; var nm = "w" + ph.seg + "_" + ph.pi + "_" + ii;
    if (it.role == "key" || it.role == "emo") {
      var U1 = mkText(it.t, it.font, it.size, INK, Math.max(4, it.size / 16)); U1.name = nm + "_ink"; animText(U1, it, ph, ii, n, true);
      var hS = Math.round(it.size * 2.2), wS = Math.round(it.adv + it.size * .9);
      var G = comp.layers.addSolid([1, 1, 1], nm + "_grad", wS, hS, 1); G.property("Transform").property("Position").setValue([it.cx, it.base - .3 * it.size]);
      var rp = eff(G, "Gradient Ramp"); rp.property("Start of Ramp").setValue([wS / 2, .6 * it.size]); rp.property("Start Color").setValue(ph.k0.concat([1]));
      rp.property("End of Ramp").setValue([wS / 2, 1.75 * it.size]); rp.property("End Color").setValue(ph.k1.concat([1]));
      var M = mkText(it.t, it.font, it.size, [1, 1, 1], 0); M.name = nm + "_matte"; animText(M, it, ph, ii, n, false);
      G.inPoint = M.inPoint; G.outPoint = M.outPoint; G.setTrackMatte(M, TrackMatteType.ALPHA);
    } else {
      var X = mkText(it.t, it.font, it.size, it.role == "soft" ? ph.sc : ph.tc, 0); X.name = nm; animText(X, it, ph, ii, n, false);
    }
  }
}
// ------------------------------------------------------------------ identity mark (small -> moves to centre for the call to action)
var TM = DATA.tm, NATW = DATA.logoW;
var LG = comp.layers.add(foot("/home/claude/ec/nine/logo.png")), HL = comp.layers.add(foot("/home/claude/ec/nine/halo.png")), RG = comp.layers.add(foot("/home/claude/ec/nine/ring.png"));
LG.name = "identity_mark"; HL.name = "identity_halo"; RG.name = "identity_ring";
function logoPos(L, extraY) { L.property("Transform").property("Position").expression = 'var m=effect("M")("Slider");[360,92+528*m]'; }
keyPath(addSlider(LG, "M"), [{ t: TM, v: 0 }, { t: TM + 1, v: 1, b: "whip" }]);
keyPath(addSlider(LG, "A"), [{ t: .5, v: 0 }, { t: 1.2, v: .72, b: "soft" }, { t: TM, v: .72, b: "linear" }, { t: TM + 1, v: 1, b: "whip" }]);
logoPos(LG);
LG.property("Transform").property("Scale").expression = 'var m=effect("M")("Slider");var u=Math.max(0,(time-' + TM + ')/1);var w=56+120*m+12*Math.sin(Math.min(1,u)*Math.PI)*(u<1?1:0)+(u>1?176*.018*Math.sin((time-' + TM + '-1)*2.2):0);[100*w/' + NATW + ',100*w/' + NATW + ']';
LG.property("Transform").property("Opacity").expression = '100*effect("A")("Slider")';
keyPath(addSlider(HL, "M"), [{ t: TM, v: 0 }, { t: TM + 1, v: 1, b: "whip" }]); logoPos(HL);
HL.inPoint = TM - .05; keyPath(HL.property("Transform").property("Opacity"), [{ t: TM, v: 0 }, { t: TM + .8, v: 100, b: "soft" }]);
var tr4 = TM + .95; RG.inPoint = tr4 - .05; RG.outPoint = tr4 + 1.1;
keyPath(addSlider(RG, "R"), [{ t: tr4, v: 0 }, { t: tr4 + 1.05, v: 1, b: "out_expo" }]); keyPath(addSlider(RG, "RL"), [{ t: tr4, v: 0 }, { t: tr4 + 1.05, v: 1, b: "linear" }]);
RG.property("Transform").property("Position").setValue([360, 620]);
RG.property("Transform").property("Scale").expression = 'var r=effect("R")("Slider");var s=100*(40+190*r)/200;[s,s]';
RG.property("Transform").property("Opacity").expression = '59*(1-effect("RL")("Slider"))';
// ------------------------------------------------------------------ fade in / out
var FD = comp.layers.addSolid([0, 0, 0], "fade_ink", W, H, 1);
keyPath(FD.property("Transform").property("Opacity"), [{ t: 0, v: 100 }, { t: .4, v: 0, b: "soft" }, { t: DATA.end - .45, v: 0, b: "linear" }, { t: DATA.end, v: 100, b: "in_cubic" }]);
writeLn("layers: " + comp.numLayers);
