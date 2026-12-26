# EffectCraft Short Demo (9:16 Vertical)

سكريبت تجريبي قصير (6 ثوانٍ، 1080×1920، 30fps) متوافق مع نموذج كائنات ExtendScript في **EffectCraft**.

## محتوى المشهد (`Main`)
- خلفية داكنة سينمائية (`BG_Dark`).
- كتلة إضاءة زرقاء ناعمة بحركة تكبير ودوران خفيف (`Accent_Glow_Block`).
- شارة علوية (`Label_Top`): `EFFECTCRAFT • LIVE TEST`.
- عنوان رئيسي متحرك بتنعيم `Easy Ease`: `أفكار تتحرك بسرعة الضوء`.
- خط فاصل متحرك وعنوان فرعي (`Subtitle_Bottom`).
- شريط تقدم سفلي (`Progress_Bar`) يمتد من 0% إلى 100% خلال مدة الفيديو.

## أوامر التشغيل والريندر عبر `effectcraft-cli`

```bash
# 1. إنشاء مشروع EffectCraft من السكريبت
effectcraft-cli script demo_effectcraft/short_demo.jsx --save-as demo_effectcraft/short_demo.ecproj

# 2. معاينة إطار ثابت عند الثانية 2.0 للتأكد من التكوين
effectcraft-cli render-frame --project demo_effectcraft/short_demo.ecproj --comp Main --time 2.0 --out demo_effectcraft/preview_2s.png

# 3. تصدير الفيديو النهائي بصيغة MP4
effectcraft-cli render --project demo_effectcraft/short_demo.ecproj --comp Main --out demo_effectcraft/short_demo.mp4
```
