import sys,subprocess,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
import hype;from hype import k,V,SR,boom,bell,riser
sys.path.insert(0,hype.R+'tools');import reel
SRC='/mnt/user-data/uploads/4b805a04-runway-Create_a.mp4';F=24
def say(t,sp,pit):
    a,sr=k.create(t,voice=V,speed=sp,lang='en-us');nz=np.where(abs(a)>.012)[0];a=a[max(0,nz[0]-300):nz[-1]+1200]
    a=np.interp(np.arange(0,len(a)-1,pit*sr/SR),np.arange(len(a)),a);return np.tanh(a/np.abs(a).max()*1.9)*.62
H=1.6;E=2.9;T=H+8+E
# start, text, speed, pitch, max length
L=[(.04,"Mila! Versus the BULL!",1.15,1.0,1.5),(H+.1,"Eight seconds! Can she hold on?!",1.25,1.0,1.95),(H+2.1,"It's going WILD!",1.25,1.03,1.1),(H+3.35,"Wait! Is she SMILING?!",1.25,1.06,1.5),
(H+5,"Three!",1.1,1.0,.8),(H+6,"Two!",1.1,1.04,.8),(H+7,"One!",1.1,1.08,.8),(H+8,"SHE DID IT!",1.15,1.07,1.1),(H+9.15,"How long would YOU last?!",1.2,1.04,1.6)]
m=np.zeros(int((T+2)*SR))
def put(t,x,g=1):
    s=max(0,int(t*SR));x=x[:len(m)-s];m[s:s+len(x)]+=x*g
for t,tx,sp,pi,mx in L:
    a=say(tx,sp,pi);print(tx,round(len(a)/SR,2),'max',mx)
    if len(a)/SR>mx:a=say(tx,sp*len(a)/SR/mx*1.03,pi)
    put(t,a)
for t in(0,H,H+5,H+6,H+7):put(t,boom(),.5)
put(H,bell(),.5);put(H+8,bell(),.7);put(H+8.18,bell(),.6);put(H+8,boom(),.6);put(H+6.9,riser(1.1))
sf.write('/tmp/r.wav',m[:int(T*SR)]/1.4,SR)
raw=subprocess.run(['ffmpeg','-v','error','-i',SRC,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,1112,834,3);print(len(fr))
cx=([0,2,2.5,3.5,4.5,5,5.5,6,6.5,7,7.5,8.5,10.5,11,12],[.5,.5,.55,.62,.6,.56,.52,.55,.6,.6,.55,.5,.55,.5,.52])
W="white";P="pink"
C=[(0,H,[["MILA",200,P],["VS. THE BULL",175,W]],None),(H,H+2.05,[["8 SECONDS.",180,W],["CAN SHE HOLD ON?",150,P]],None),(H+2.05,H+3.3,[["IT'S GOING WILD!",175,W]],None),(H+3.3,H+5,[["IS SHE SMILING?!",175,P]],None),
(H+5,H+8,[["HOLD ON!",200,W]],None),(H+8,H+9.1,[["SHE DID IT!",220,P]],None),(H+9.1,T,[["HOW LONG WOULD",130,W],["YOU LAST?",210,P]],"COMMENT YOUR SECONDS")]
ov=[reel.overlay({"lines":l,**({"button":b} if b else {})}) for _,_,l,b in C]
shade=(1-np.clip((np.arange(1920)-1050)/520,0,1)*.6)[:,None,None]
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-i','/tmp/r.wav','-af','highpass=f=40,equalizer=f=3000:t=q:w=1:g=3,acompressor=threshold=-20dB:ratio=4:attack=4:release=90,aecho=0.9:0.45:80|150:0.14|0.08,loudnorm=I=-13:TP=-1.2','-ar','48000','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest','Mila_vs_Bull.mp4'],stdin=subprocess.PIPE)
font=lambda s:ImageFont.truetype(hype.R+'tools/anton.ttf',s)
for i in range(round(T*F)):
    t=i/F
    if t<H:st=8.3+t
    elif t<H+8:st=t-H
    else:st=9.1+(t-H-8)
    n=min(len(fr)-1,round(st*24));c=np.interp(st,*cx)
    q=next(j for j,x in enumerate(C) if x[0]<=t<x[1]+1e-6);lt=t-C[q][0]
    z=1.0+(.10*max(0,1-lt/.25) if q in(0,1,5) else 0)
    h=int(1112/z);w=int(h*9/16);x=int(np.clip(c*834-w/2,0,834-w));y=(1112-h)//3
    im=Image.fromarray(fr[n][y:y+h,x:x+w]).resize((1080,1920),Image.LANCZOS)
    im=Image.fromarray((np.asarray(im)*shade).astype(np.uint8))
    o=reel.pop(ov[q],lt) if q else ov[q];im.paste(o,(0,0),o);d=ImageDraw.Draw(im)
    if H<=t:
        v=min(8,t-H);s=f"{v:.1f}";col=(255,47,146) if v>=5 else (255,255,255)
        d.rounded_rectangle((48,215,300,345),30,fill=(0,0,0));d.text((174,279),s,font=font(98),fill=col,anchor='mm')
    p.stdin.write(im.tobytes())
p.stdin.close();p.wait();print(T)
