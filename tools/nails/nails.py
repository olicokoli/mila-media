import sys,subprocess,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,'/home/claude/voice')
import os;os.chdir('/home/claude/voice')
from kokoro_onnx import Kokoro
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin');HV=k.get_voice_style('af_heart');SR=48000;F=30
N='/home/claude/nails/';import glob
src=sorted(glob.glob(N+'src/*.png'));W,H=1080,1920
def fit(i):
    im=Image.open(src[i-1]).convert('RGB')
    if i==12:im=im.crop((0,130,941,1541))
    if i>15:
        s=H*1.08/im.height;return im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
    im=im.resize((W,1620),Image.LANCZOS)
    bg=im.crop((0,1220,W,1620)).transpose(Image.FLIP_TOP_BOTTOM).resize((W,460)).filter(ImageFilter.GaussianBlur(38))
    o=Image.new('RGB',(W,H));o.paste(bg,(0,1460));m=Image.new('L',(W,1620),255);ma=np.full((1620,W),255,np.uint8);ma[1500:]=np.linspace(255,0,120).astype(np.uint8)[:,None];o.paste(im,(0,0),Image.fromarray(ma));return o.resize((1167,2074),Image.LANCZOS)
G=[("TIMELESS","Timeless. You can't go wrong.",[(1,"Classic Red"),(2,"French Forever"),(14,"Milky White")]),
("DATE NIGHT","Date night. Trust me, they'll notice.",[(4,"Dark Cherry"),(5,"Black & Gold"),(10,"Rose Gold Chrome")]),
("QUIET LUXURY","Quiet luxury. If you know, you know.",[(7,"Glazed Pearl"),(8,"Gold Whisper"),(9,"Soft Mocha")]),
("ROMANTIC","Romantic. Soft, but never boring.",[(12,"Ballet Pink"),(3,"Silk Shimmer"),(13,"Champagne Sparkle")]),
("SHOWSTOPPERS","And the showstoppers. Look at that emerald.",[(6,"Midnight Sapphire"),(15,"Golden Bloom"),(11,"Emerald Marble")])]
ft=lambda n,s:ImageFont.truetype(N+n+'.ttf',s)
PF,PI,CG='playfair-display-500-normal','playfair-display-500-italic','cormorant-garamond-600-normal'
GOLD=(240,212,160);WH=(255,252,246)
def track(d,y,t,f,col,sp):
    w=sum(d.textlength(c,font=f)+sp for c in t)-sp;x=(W-w)/2
    for c in t:d.text((x,y),c,font=f,fill=col,anchor='ls');x+=d.textlength(c,font=f)+sp
    return w
def layer(draw):
    sh=Image.new('RGBA',(W,H));draw(ImageDraw.Draw(sh),(0,0,0,210),(0,0,0,210));a=sh.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda v:min(255,int(v*1.5)))
    o=Image.new('RGBA',(W,H),(0,0,0,0));o.putalpha(a);t=Image.new('RGBA',(W,H));draw(ImageDraw.Draw(t),WH+(255,),GOLD+(255,));return Image.alpha_composite(o,t)
def nail(g,n,name):
    def dr(d,w,gold):
        track(d,1362,f"{g}  \u00b7  No. {n}",ft(CG,60),gold,7)
        s=118
        while d.textlength(name,font=ft(PI,s))>930:s-=4
        d.text((W/2,1492),name,font=ft(PI,s),fill=w,anchor='ms');d.line((470,1545,610,1545),fill=gold,width=3)
    return layer(dr)
def intro(d,w,g):
    d.text((W/2,1235),"15",font=ft(PF,250),fill=g,anchor='ms');d.text((W/2,1365),"Nail Looks",font=ft(PI,128),fill=w,anchor='ms');track(d,1460,"FOR 2027",ft(CG,72),g,16)
def outro(d,w,g):
    d.text((W/2,1250),"Which number",font=ft(PI,116),fill=w,anchor='ms');d.text((W/2,1385),"is so you?",font=ft(PI,140),fill=g,anchor='ms');track(d,1500,"SAVE IT FOR YOUR NEXT APPOINTMENT",ft(CG,44),w,2)
def say(t,sp):
    a,sr=k.create(t,voice=HV,speed=sp,lang='en-us');nz=np.where(abs(a)>.01)[0];a=a[max(0,nz[0]-400):nz[-1]+1800];return np.interp(np.arange(0,len(a)-1,sr/SR),np.arange(len(a)),a)/np.abs(a).max()*.6
SH=[];V=[];T=0
def add(sec):
    global T;T+=sec
a=say("Fifteen nail looks for twenty twenty-seven.",.98);V.append((.15,a));s=max(2.6,len(a)/SR+.35);SH.append((16,layer(intro),s));T=s;spark=[];n=0
SAY=["Timeless. Classic red.","French forever.","Milky white. You can't go wrong.","Date night. Dark cherry.","Black and gold.","Rose gold chrome. They'll notice.","Quiet luxury. Glazed pearl.","Gold whisper.","Soft mocha. If you know, you know.","Romantic. Ballet pink.","Silk shimmer.","Champagne sparkle. Soft, but never boring.","The showstoppers. Midnight sapphire.","Golden bloom.","And this one. Emerald marble."]
for g,line,L in G:
    spark.append(T)
    for i,name in L:
        a=say(SAY[n],.95);n+=1;V.append((T+.25,a));per=round(max(2.1,len(a)/SR+.75)*F)/F;print(name,round(per,2));SH.append((i,nail(g,n,name),per));T+=per
a=say("Which number is so you? Save it for your next appointment.",.98);V.append((T+.15,a));e=len(a)/SR+1.1;SH.append((17,layer(outro),e));T+=e
m=np.zeros(int((T+2)*SR))
for t,a in V:s=int(t*SR);m[s:s+len(a)]+=a
t=np.arange(int(.9*SR))/SR
for st in spark:
    for j,f in enumerate((2093,3136,4186)):s=int((st+j*.045)*SR);m[s:s+len(t)]+=np.sin(2*np.pi*f*t)*np.exp(-t/.16)*.022
sf.write('/tmp/n.wav',m[:int(T*SR)],SR)
if 'gal' in sys.argv:
    os.makedirs(N+'gal',exist_ok=True)
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','/tmp/n.wav','-af','highpass=f=70,acompressor=threshold=-18dB:ratio=2.5,loudnorm=I=-15:TP=-1.5','-ar','48000','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',N+'Mila_15_Nail_Looks.mp4'],stdin=subprocess.PIPE)
prev=None;yy=np.arange(H)
sd=(1-np.clip((yy-1130)/330,0,1)*.62)[:,None,None]
for c,(i,ov,sec) in enumerate(SH):
    im=fit(i);nf=round(sec*F);mila=i>15
    for j in range(nf):
        q=j/nf;z=(1.0+.05*q) if not mila else (1.12+.10*q);w=W*1.08/z;h=H*1.08/z if not mila else H*1.08/z;w=min(w,im.width);h=w*H/W
        x=(im.width-w)*(.5 if not mila else .42);y=(im.height-h)*(.12 if not mila else .05)
        fr=im.resize((W,H),Image.BICUBIC,box=(x,y,x+w,y+h));fr=Image.fromarray((np.asarray(fr)*sd).astype(np.uint8))
        o=ov
        if j<8 and c: o=ov.copy();o.putalpha(ov.split()[3].point(lambda v:int(v*(j+1)/9)))
        fr.paste(o,(0,0),o)
        if prev is not None and j<11:fr=Image.blend(prev,fr,(j+1)/12)
        if j==nf-1:prev=fr
        if 'gal' in sys.argv and j==nf//2:fr.save(N+f'gal/Nail_{c+1:02}.jpg',quality=93)
        p.stdin.write(fr.tobytes())
p.stdin.close();p.wait();print('T',round(T,1))
