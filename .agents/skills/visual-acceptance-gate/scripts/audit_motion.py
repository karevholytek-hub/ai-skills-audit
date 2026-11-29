#!/usr/bin/env python3
"""Measures GIF/animated WebP timing and makes a 12-frame contact sheet. NOT a quality pass."""
import argparse,json,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageChops,ImageStat
p=argparse.ArgumentParser()
p.add_argument("input");p.add_argument("--out",default="motion-audit")
a=p.parse_args(); src=Path(a.input); out=Path(a.out);out.mkdir(exist_ok=True,parents=True)
im=Image.open(src); frames=[];durations=[];changes=[];prev=None
for i in range(getattr(im,"n_frames",1)):
 im.seek(i); f=im.convert("RGB").copy();frames.append(f)
 durations.append(int(im.info.get("duration",0) or 0))
 if prev is not None:
  changes.append(sum(ImageStat.Stat(ImageChops.difference(f,prev)).mean)/3)
 prev=f
ids=sorted({round(i*(len(frames)-1)/max(1,min(len(frames),12)-1)) for i in range(min(len(frames),12))})
tw,th=320,224;canvas=Image.new("RGB",(tw*4,th*math.ceil(len(ids)/4)),"#eeeeee");d=ImageDraw.Draw(canvas)
for j,i in enumerate(ids):
 f=frames[i].copy();f.thumbnail((tw-8,th-32))
 x=j%4*tw;y=j//4*th;canvas.paste(f,(x+(tw-f.width)//2,y+2))
 d.text((x+8,y+th-25),f"Frame {i} @ {sum(durations[:i])/1000:.2f}s",fill="black")
canvas.save(out/"contact-sheet.jpg",quality=92)
t=sum(durations)
metrics={"frames":len(frames),"duration_ms":t,"fps":round(1000*len(frames)/t,2) if t else None,"mean_frame_difference":round(sum(changes)/len(changes),2) if changes else None,"automated_PASS":False}
(out/"metrics.json").write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(metrics,ensure_ascii=False,indent=2))
if metrics["fps"] is not None and metrics["fps"]<24:print("FAIL-RISK: less than 24 encoded frames/s; not smooth-playback evidence")
