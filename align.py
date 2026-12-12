# -*- coding: utf-8 -*-
"""Distribute words over detected speech segments, snapping boundaries to energy minima of the real audio."""
import numpy as np, subprocess, json, re, unicodedata
from script_data import SEGMENTS, PHRASES
AUDIO="/mnt/user-data/uploads/الفيديو_1.mp3"
SR=16000
raw=subprocess.run(["ffmpeg","-v","error","-i",AUDIO,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
y=np.frombuffer(raw,dtype=np.float32)
hop=int(SR*0.01)
n=len(y)//hop
rms=np.sqrt((y[:n*hop].reshape(n,hop)**2).mean(1)+1e-12)
db=20*np.log10(rms+1e-9)
k=np.ones(5)/5; dbs=np.convolve(db,k,'same')   # 50ms smoothing
def snap(t,lo,hi,rad):
    a=max(lo,int((t-rad)*100)); b=min(hi,int((t+rad)*100))
    if b<=a: return t
    return (a+int(np.argmin(dbs[a:b])))/100
def clean(w): return re.sub(r"[\u064B-\u0652*،,…؟!\.]", "", w)
def weight(w):
    c=clean(w); return max(2.0, len(c)+1.2)
out=[]
for si,((s,e),phr) in enumerate(zip(SEGMENTS,PHRASES)):
    words=[]; pidx=[]
    for pi,p in enumerate(phr):
        em=False; ptoks=[]
        for t in p.split(" "):
            key=em or ("*" in t)
            if t.count("*")%2==1: em=not em
            ptoks.append((t.replace("*",""),key))
        for t,key in ptoks: words.append((t,key,pi))
    # weights with pause weight at phrase ends
    ws=[]; 
    for i,(t,key,pi) in enumerate(words):
        w=weight(t)
        last=(i==len(words)-1) or words[i+1][2]!=pi
        ws.append(w); 
        if last and i!=len(words)-1: ws.append(-2.2)   # pause token
    tot=sum(abs(x) for x in ws)
    # cumulative boundaries
    bounds=[]; c=0
    for x in ws: bounds.append(c); c+=abs(x)
    bounds.append(c)
    scale=(e-s)/tot
    times=[s+b*scale for b in bounds]
    # snap interior boundaries to energy minima (wider at phrase pauses)
    lo=int(s*100); hi=int(e*100)
    for j in range(1,len(times)-1):
        rad=0.22 if ws[j-1]<0 or ws[j]<0 else 0.07
        times[j]=snap(times[j],lo,hi,rad)
    # enforce monotonic
    for j in range(1,len(times)): times[j]=max(times[j],times[j-1]+0.04)
    wi=0
    for j,x in enumerate(ws):
        if x<0: continue
        t,key,pi=words[wi]; wi+=1
        out.append(dict(seg=si,phrase=pi,text=t,key=key,t0=round(times[j],3),t1=round(times[j+1],3)))
json.dump(out,open("words.json","w"),ensure_ascii=False,indent=0)
print(len(out),"words")
for si in (0,1,3,11):
    print(si,[ (w['text'],w['t0'],w['t1']) for w in out if w['seg']==si][:9])
