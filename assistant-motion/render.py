import math, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import arabic_reshaper
from bidi.algorithm import get_display

W,H,FPS,DURATION=720,1280,24,15
OUT="assistant-motion/assistant-cut.mp4"
os.makedirs("assistant-motion",exist_ok=True)
font_path="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
font_bold="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def ar(s): return get_display(arabic_reshaper.reshape(s))
def ease(x):
    x=max(0,min(1,x)); return x*x*(3-2*x)
def textfit(draw, txt, size, y, color, xcenter=W//2, bold=True, alpha=255):
    f=ImageFont.truetype(font_bold if bold else font_path,size)
    txt=ar(txt)
    box=draw.textbbox((0,0),txt,font=f,stroke_width=0)
    x=xcenter-(box[2]-box[0])//2
    draw.text((x,y),txt,font=f,fill=(*color,alpha),stroke_width=1,stroke_fill=(0,0,0,alpha//3))
def render_frame(i):
    t=i/FPS
    # animated midnight gradient base
    im=Image.new("RGB",(W,H))
    px=im.load()
    for y in range(H):
        for x in range(W):
            wave=(math.sin(x*.012+t*1.2)+math.cos(y*.009-t*.8))*0.5
            px[x,y]=(int(5+7*(y/H)+max(0,wave)*8),int(8+10*(y/H)+max(0,wave)*12),int(22+34*(y/H)+max(0,wave)*28))
    glow=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glow)
    # orbiting luminous strokes
    for k in range(5):
        yy=int(210+k*205+math.sin(t*1.5+k)*55)
        xoff=int(math.sin(t*.9+k)*150)
        gd.rounded_rectangle((xoff-220,yy-3,xoff+430,yy+3),radius=4,fill=(36,190,255,75-k*9))
    glow=glow.filter(ImageFilter.GaussianBlur(28))
    im=Image.alpha_composite(im.convert("RGBA"),glow)
    d=ImageDraw.Draw(im)
    # scene-based kinetic typography
    scenes=[
      (0,5,["كل فكرة كبيرة","تبدأ بلحظة شك"],"الفكرة"),
      (5,10,["ثم تتحول","إلى قرار"],"القرار"),
      (10,15,["والقرار؟","يصنع أثرًا"],"الأثر")
    ]
    for a,b,lines,tag in scenes:
      if a<=t<b:
        local=t-a; fade=ease(min(1,local/.55))*ease(min(1,(b-t)/.45))
        slide=int((1-ease(min(1,local/.65)))*90)
        # accent index bar / framing
        d.rounded_rectangle((62,150,658,156),radius=3,fill=(60,210,255,int(190*fade)))
        d.rounded_rectangle((62,1120,658,1126),radius=3,fill=(60,210,255,int(110*fade)))
        # kinetic background word
        f=ImageFont.truetype(font_bold,112)
        ghost=ar(tag)
        d.text((W//2-230+int(math.sin(t*2)*18),470),ghost,font=f,fill=(90,150,220,int(24*fade)))
        for j,line in enumerate(lines):
          textfit(d,line,66 if j==0 else 74,520+j*105+slide,(245,249,255),alpha=int(255*fade))
        # small label
        textfit(d,"MOTION STUDY  /  01",22,190,(75,220,255),alpha=int(230*fade))
        # glowing particle constellation
        for p in range(34):
          xx=int((p*97+t*85)%W); yy=int((p*173+math.sin(t+p)*80)%H)
          r=1+(p%3)
          d.ellipse((xx-r,yy-r,xx+r,yy+r),fill=(110,220,255,int(110*fade)))
        break
    # vignette
    v=Image.new("RGBA",(W,H),(0,0,0,0)); vd=ImageDraw.Draw(v)
    for k in range(18):
      alpha=3+k
      vd.rectangle((k*5,k*5,W-k*5,H-k*5),outline=(0,0,0,alpha),width=8)
    im=Image.alpha_composite(im,v)
    return im.convert("RGB")

tmp="assistant-motion/frames"
os.makedirs(tmp,exist_ok=True)
total=FPS*DURATION
for i in range(total):
    render_frame(i).save(f"{tmp}/frame_{i:04d}.jpg",quality=92)
subprocess.run(["ffmpeg","-y","-framerate",str(FPS),"-i",f"{tmp}/frame_%04d.jpg","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart",OUT],check=True)
print("Rendered:",OUT)
