// EffectCraft Short Demo Reel (9:16 Vertical, 1080x1920, 30fps, 6 seconds)
// Compatible with EffectCraft's After Effects-style ExtendScript object model.
// Usage:
//   effectcraft-cli script demo_effectcraft/short_demo.jsx --save-as demo_effectcraft/short_demo.ecproj
//   effectcraft-cli render --project demo_effectcraft/short_demo.ecproj --comp Main --out demo_effectcraft/short_demo.mp4

(function () {
    app.beginUndoGroup("Create EffectCraft Short Demo");

    var WIDTH = 1080;
    var HEIGHT = 1920;
    var FPS = 30;
    var DURATION = 6.0;

    var comp = app.project.items.addComp("Main", WIDTH, HEIGHT, 1.0, DURATION, FPS);
    comp.bgColor = [0.03, 0.04, 0.08];

    // Helper: safely apply Easy Ease to a property's keyframes
    function applyEasyEase(prop, influence) {
        if (!prop || !prop.numKeys || prop.numKeys < 1) return;
        var inf = influence || 75;
        for (var i = 1; i <= prop.numKeys; i++) {
            try {
                var easeIn = new KeyframeEase(0, inf);
                var easeOut = new KeyframeEase(0, inf);
                prop.setTemporalEaseAtKey(i, [easeIn], [easeOut]);
            } catch (e) {
                try {
                    var easeIn2 = new KeyframeEase(0, inf);
                    var easeOut2 = new KeyframeEase(0, inf);
                    prop.setTemporalEaseAtKey(i, [easeIn2, easeIn2], [easeOut2, easeOut2]);
                } catch (e2) {
                    // Skip if property dimensionality doesn't accept 1D/2D ease
                }
            }
        }
    }

    // 1. Background Solid
    var bg = comp.layers.addSolid([0.04, 0.05, 0.10], "BG_Dark", WIDTH, HEIGHT, 1.0, DURATION);
    bg.locked = true;

    // 2. Accent Ambient Glow Card (Solid with animated scale/opacity)
    var glowCard = comp.layers.addSolid([0.12, 0.42, 0.95], "Accent_Glow_Block", 760, 760, 1.0, DURATION);
    var glowPos = glowCard.property("ADBE Transform Group").property("ADBE Position");
    glowPos.setValue([WIDTH / 2, HEIGHT * 0.48]);
    var glowScale = glowCard.property("ADBE Transform Group").property("ADBE Scale");
    glowScale.setValueAtTime(0.0, [40, 40]);
    glowScale.setValueAtTime(1.1, [100, 100]);
    glowScale.setValueAtTime(5.2, [106, 106]);
    glowScale.setValueAtTime(6.0, [75, 75]);
    applyEasyEase(glowScale, 80);

    var glowOp = glowCard.property("ADBE Transform Group").property("ADBE Opacity");
    glowOp.setValueAtTime(0.0, 0);
    glowOp.setValueAtTime(0.9, 18);
    glowOp.setValueAtTime(5.2, 18);
    glowOp.setValueAtTime(6.0, 0);
    applyEasyEase(glowOp, 70);

    var glowRot = glowCard.property("ADBE Transform Group").property("ADBE Rotate Z");
    glowRot.setValueAtTime(0.0, -8);
    glowRot.setValueAtTime(6.0, 8);
    applyEasyEase(glowRot, 65);

    // 3. Top Pill Label
    var tagLayer = comp.layers.addText("EFFECTCRAFT  •  LIVE TEST");
    tagLayer.name = "Label_Top";
    try {
        var tagProp = tagLayer.property("Source Text");
        var tagDoc = tagProp.value;
        tagDoc.fontSize = 34;
        tagDoc.fillColor = [0.65, 0.80, 1.0];
        tagDoc.applyFill = true;
        tagDoc.justification = ParagraphJustification.CENTER_JUSTIFY;
        tagProp.setValue(tagDoc);
    } catch (e) {}

    var tagPos = tagLayer.property("ADBE Transform Group").property("ADBE Position");
    tagPos.setValueAtTime(0.0, [WIDTH / 2, HEIGHT * 0.34]);
    tagPos.setValueAtTime(0.8, [WIDTH / 2, HEIGHT * 0.36]);
    applyEasyEase(tagPos, 78);

    var tagOp = tagLayer.property("ADBE Transform Group").property("ADBE Opacity");
    tagOp.setValueAtTime(0.0, 0);
    tagOp.setValueAtTime(0.6, 95);
    tagOp.setValueAtTime(5.3, 95);
    tagOp.setValueAtTime(6.0, 0);
    applyEasyEase(tagOp, 70);

    // 4. Main Headline Text
    var titleLayer = comp.layers.addText("أفكار تتحرك\nبسرعة الضوء");
    titleLayer.name = "Headline_Main";
    try {
        var titleProp = titleLayer.property("Source Text");
        var titleDoc = titleProp.value;
        titleDoc.fontSize = 104;
        titleDoc.fillColor = [0.97, 0.98, 1.0];
        titleDoc.applyFill = true;
        titleDoc.leading = 132;
        titleDoc.justification = ParagraphJustification.CENTER_JUSTIFY;
        titleProp.setValue(titleDoc);
    } catch (e) {}

    var titlePos = titleLayer.property("ADBE Transform Group").property("ADBE Position");
    titlePos.setValueAtTime(0.25, [WIDTH / 2, HEIGHT * 0.56]);
    titlePos.setValueAtTime(1.15, [WIDTH / 2, HEIGHT * 0.48]);
    titlePos.setValueAtTime(5.2, [WIDTH / 2, HEIGHT * 0.47]);
    titlePos.setValueAtTime(6.0, [WIDTH / 2, HEIGHT * 0.43]);
    applyEasyEase(titlePos, 82);

    var titleScale = titleLayer.property("ADBE Transform Group").property("ADBE Scale");
    titleScale.setValueAtTime(0.25, [86, 86]);
    titleScale.setValueAtTime(1.15, [100, 100]);
    titleScale.setValueAtTime(5.2, [103, 103]);
    titleScale.setValueAtTime(6.0, [94, 94]);
    applyEasyEase(titleScale, 80);

    var titleOp = titleLayer.property("ADBE Transform Group").property("ADBE Opacity");
    titleOp.setValueAtTime(0.25, 0);
    titleOp.setValueAtTime(0.95, 100);
    titleOp.setValueAtTime(5.3, 100);
    titleOp.setValueAtTime(6.0, 0);
    applyEasyEase(titleOp, 75);

    // 5. Subtitle Text
    var subLayer = comp.layers.addText("تجربة مونتاج مؤتمتة بالكامل عبر GitHub");
    subLayer.name = "Subtitle_Bottom";
    try {
        var subProp = subLayer.property("Source Text");
        var subDoc = subProp.value;
        subDoc.fontSize = 44;
        subDoc.fillColor = [0.72, 0.78, 0.88];
        subDoc.applyFill = true;
        subDoc.justification = ParagraphJustification.CENTER_JUSTIFY;
        subProp.setValue(subDoc);
    } catch (e) {}

    var subPos = subLayer.property("ADBE Transform Group").property("ADBE Position");
    subPos.setValueAtTime(0.75, [WIDTH / 2, HEIGHT * 0.64]);
    subPos.setValueAtTime(1.55, [WIDTH / 2, HEIGHT * 0.60]);
    applyEasyEase(subPos, 78);

    var subOp = subLayer.property("ADBE Transform Group").property("ADBE Opacity");
    subOp.setValueAtTime(0.75, 0);
    subOp.setValueAtTime(1.45, 92);
    subOp.setValueAtTime(5.2, 92);
    subOp.setValueAtTime(6.0, 0);
    applyEasyEase(subOp, 70);

    // 6. Bottom Progress Bar (Solid animating horizontal scale)
    var bar = comp.layers.addSolid([0.24, 0.56, 1.0], "Progress_Bar", 820, 10, 1.0, DURATION);
    var barTransform = bar.property("ADBE Transform Group");
    barTransform.property("ADBE Anchor Point").setValue([0, 5]);
    barTransform.property("ADBE Position").setValue([130, HEIGHT - 160]);
    var barScale = barTransform.property("ADBE Scale");
    barScale.setValueAtTime(0.0, [0, 100]);
    barScale.setValueAtTime(5.8, [100, 100]);
    applyEasyEase(barScale, 40);

    // 7. Divider line above subtitle
    var line = comp.layers.addSolid([0.30, 0.58, 1.0], "Divider_Line", 260, 4, 1.0, DURATION);
    var linePos = line.property("ADBE Transform Group").property("ADBE Position");
    linePos.setValue([WIDTH / 2, HEIGHT * 0.555]);
    var lineScale = line.property("ADBE Transform Group").property("ADBE Scale");
    lineScale.setValueAtTime(0.55, [0, 100]);
    lineScale.setValueAtTime(1.25, [100, 100]);
    lineScale.setValueAtTime(5.3, [100, 100]);
    lineScale.setValueAtTime(6.0, [0, 100]);
    applyEasyEase(lineScale, 82);

    app.endUndoGroup();
})();
