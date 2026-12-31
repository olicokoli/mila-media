"""Mila reel template: still images -> muted 1080x1920 reel with punch-in zooms and big captions.
Usage: python3 tools/reel.py config.json out.mp4
config: {"scenes":[{"image":"path","sec":1.0,"zoom":[1.0,1.12],"focus":[0.5,0.3],
  "lines":[["TEXT",150,"white|pink"]], "badge":"1", "progress":[3,8], "button":"COMMENT 1, 2 OR 3"}]}
Needs: ffmpeg, pillow, numpy. No audio on purpose: the song is chosen in the app."""
import sys, json, math, subprocess, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,F=1080,1920,30; PINK=(255,45,140); COL={"white":(255,255,255),"pink":PINK}
HERE=os.path.dirname(os.path.abspath(__file__)); font=lambda s:ImageFont.truetype(f"{HERE}/anton.ttf",s)
def fit(d,t,s,mw=940):
    while d.textlength(t,font=font(s))>mw: s-=4
    return s
def ctext(d,y,t,s,c,sw=4): d.text(((W-d.textlength(t,font=font(s)))/2,y),t,font=font(s),fill=c,stroke_width=sw,stroke_fill=(0,0,0))
def overlay(sc):
    o=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(o)
    L=[(t,fit(d,t,s),COL[c]) for t,s,c in sc.get("lines",[])]
    h=sum(s*1.13 for _,s,_ in L); y=1395-h if (sc.get("button") or sc.get("progress")) else 1530-h
    if sc.get("badge"):
        d.ellipse((445,y-205,635,y-15),fill=PINK); s=130; d.text(((W-d.textlength(sc["badge"],font=font(s)))/2,y-207),sc["badge"],font=font(s),fill="white")
    for t,s,c in L: ctext(d,y-s*.12,t,s,c); y+=s*1.13
    if sc.get("progress"):
        k,n=sc["progress"]; w=800/n
        for i in range(n): d.rounded_rectangle((140+i*w,1480,140+(i+1)*w-16,1502),11,fill=PINK if i<k else (255,255,255,90))
    if sc.get("button"):
        s=fit(d,sc["button"],66,680); w=d.textlength(sc["button"],font=font(s)); d.rounded_rectangle((W/2-w/2-45,1420,W/2+w/2+45,1530),30,fill="white"); ctext(d,1475-s*.76,sc["button"],s,(15,15,20),0)
    return o
def pop(o,p):
    s=1+.22*(1-min(1,p/.13))**3
    if s<1.004: return o
    w,h=int(W/s),int(H/s); y=int(1330-1330/s); return o.crop(((W-w)//2,y,(W-w)//2+w,y+h)).resize((W,H),Image.BILINEAR)
def main(cfg,out):
    base=os.path.dirname(os.path.abspath(cfg)); S=json.load(open(cfg))["scenes"]
    g=(np.clip((np.arange(H)-1000)/520,0,1)*.78)[:,None,None].astype(np.float32)
    p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(F),"-i","-","-c:v","libx264","-crf","17","-pix_fmt","yuv420p","-movflags","+faststart",out],stdin=subprocess.PIPE)
    for n,sc in enumerate(S):
        im=Image.open(os.path.join(base,sc["image"])).convert("RGB"); s=max(1.25*H/im.height,1.25*W/im.width); im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
        N=round(sc["sec"]*F); z0,z1=sc.get("zoom",[1,1.1]); fx,fy=sc.get("focus",[.5,.3]); ov=overlay(sc)
        for j in range(N):
            q=j/max(1,N-1); z=z0+(z1-z0)*(1-(1-q)**2.2); cw,ch=W*1.25/z,H*1.25/z; sh=26*math.exp(-j/2.2) if n else 0
            x=min(max((im.width-cw)*fx+sh*math.sin(j*2.4),0),im.width-cw); y=min(max((im.height-ch)*fy+sh*.6*math.cos(j*2.9),0),im.height-ch)
            fr=im.resize((W,H),Image.BICUBIC,box=(x,y,x+cw,y+ch))
            if n and j<2: fr=fr.filter(ImageFilter.BoxBlur(14-8*j))
            a=np.asarray(fr,np.float32)*(1-g)
            if n and j<3: a+=(np.array(PINK,np.float32)-a)*(.42-.15*j)
            fr=Image.fromarray(a.clip(0,255).astype(np.uint8)); o=pop(ov,j/F); fr.paste(o,(0,0),o); p.stdin.write(fr.tobytes())
    p.stdin.close(); sys.exit(p.wait())
if __name__=="__main__": main(*sys.argv[1:3])
