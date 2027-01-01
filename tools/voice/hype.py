"""Hype reel: each phrase = own shot. python3 hype.py  (needs kokoro model files next to it)"""
import json,subprocess,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
R='/home/claude/mila-media/';SR=48000
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin');V=(k.get_voice_style('am_puck')*.6+k.get_voice_style('am_adam')*.4).astype(np.float32)
W="white";P="pink";rng=np.random.default_rng(3)
def env(n,t):return np.exp(-np.arange(n)/SR/t)
def boom():
    n=int(.6*SR);t=np.arange(n)/SR;f=45+110*np.exp(-t*22);x=np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,.16);x[:1500]+=rng.normal(0,.35,1500)*env(1500,.008);return x*.75
def bell():
    n=int(1.3*SR);t=np.arange(n)/SR;return sum(a*np.sin(2*np.pi*f*t)*np.exp(-t/d) for f,a,d in((820,.5,.5),(1655,.32,.35),(2470,.22,.22),(3380,.15,.14),(4420,.1,.08)))*.5
def riser(s):
    n=int(s*SR);x=rng.normal(0,1,n);y=np.zeros(n);a=np.linspace(.03,.6,n);p=0.
    for i in range(n):p+=a[i]*(x[i]-p);y[i]=p
    return y*np.linspace(0,1,n)**2*.28
def make(out,img,shots):
    A=[];D=[];ev=[];T=0
    for i,(txt,sp,pit,gap,z,f,lines,btn,fx) in enumerate(shots):
        a,sr=k.create(txt,voice=V,speed=sp,lang='en-us');nz=np.where(abs(a)>.012)[0];a=a[max(0,nz[0]-300):nz[-1]+1200]
        a=np.interp(np.arange(0,len(a)-1,pit*sr/SR),np.arange(len(a)),a)
        a=np.tanh(a/np.abs(a).max()*1.9)*.62
        n=round((.05+len(a)/SR+gap)*30);D.append(n/30);b=np.zeros(int(n/30*SR));s=int(.05*SR);b[s:s+len(a)]=a[:len(b)-s];A.append(b)
        for q in fx.split():ev.append((T,q))
        T+=n/30
    v=np.concatenate(A);m=np.zeros(len(v)+SR*2);m[:len(v)]+=v
    for t,q in ev:
        if q=='rise':x=riser(1.1);s=max(0,int((t-1.1)*SR));
        else:x={'boom':boom,'bell':bell}[q]();s=int(t*SR)
        m[s:s+len(x)]+=x[:len(m)-s]*(.55 if q!='rise' else 1)
    sf.write('/tmp/h.wav',m[:len(v)]/1.4,SR)
    S=[]
    for (t,sp,pi,g,z,f,l,btn,fx),d in zip(shots,D):
        c={"image":f"../2027-01/india_src/{img}.jpg","sec":d,"zoom":z,"focus":f,"lines":l}
        if btn:c["button"]=btn
        S.append(c)
    c=R+f'tools/{out}.json';json.dump({"scenes":S},open(c,'w'),indent=1)
    subprocess.run(['python3',R+'tools/reel.py',c,'/tmp/v.mp4'],check=True)
    subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/v.mp4','-i','/tmp/h.wav','-af','highpass=f=40,equalizer=f=3000:t=q:w=1:g=3,acompressor=threshold=-20dB:ratio=4:attack=4:release=90,aecho=0.9:0.45:80|150:0.14|0.08,loudnorm=I=-13:TP=-1.2','-ar','48000','-c:v','copy','-c:a','aac','-b:a','192k','-shortest',out+'.mp4'],check=True)
    print(out,round(T,1),[round(x,1) for x in D])
if __name__=='__main__':
    make('Mila_Wrestler_Hype',22,[
    ("This should NOT be possible!",1.2,1.0,.05,[1.9,2.4],[.75,.4],[["THIS SHOULD",150,W],["NOT BE POSSIBLE",170,P]],None,'boom'),
    ("A giant wrestler!",1.25,1.0,.03,[2.0,2.3],[1,.1],[["A GIANT WRESTLER",165,W]],None,'boom'),
    ("Against HER!",1.2,1.03,.1,[2.3,2.0],[.35,.12],[["AGAINST HER?!",190,P]],None,'boom bell'),
    ("He's shaking!",1.3,1.03,.0,[2.4,2.6],[1,.08],[["HE'S SHAKING!",185,W]],None,''),
    ("He's losing it!",1.3,1.06,.05,[1.7,2.0],[1,.3],[["HE'S LOSING IT!",185,W]],None,'boom'),
    ("And she is SMILING?!",1.2,1.07,.12,[2.6,2.2],[.33,.12],[["SHE'S SMILING?!",190,P]],None,'boom'),
    ("Three!",1.15,1.0,.08,[1.8,1.9],[.75,.4],[["3",330,W]],None,'rise boom'),
    ("Two!",1.15,1.04,.08,[2.1,2.2],[.75,.4],[["2",330,P]],None,'boom'),
    ("One!",1.15,1.08,.1,[2.4,2.6],[.75,.4],[["1",330,W]],None,'boom'),
    ("Who wins?! Comment NOW!",1.2,1.05,.7,[1.3,1.0],[.6,.2],[["WHO WINS?!",200,P]],"COMMENT: HER OR HIM",'boom bell')])
    make('Mila_Tauziehen_Hype',23,[
    ("Nobody believes what happens here!",1.25,1.0,.05,[1.8,2.3],[0,.75],[["NOBODY BELIEVES",160,W],["THIS ROPE",190,P]],None,'boom'),
    ("Five giants!",1.25,1.0,.0,[2.1,2.4],[.95,.12],[["5 GIANTS!",210,W]],None,'boom'),
    ("Plus Mila!",1.2,1.03,.1,[2.3,2.0],[.3,.12],[["PLUS MILA!",210,P]],None,'boom bell'),
    ("Pulling with EVERYTHING they've got!",1.3,1.03,.05,[1.0,1.2],[.6,.2],[["PULLING WITH",130,W],["EVERYTHING!",200,P]],None,''),
    ("And they're STILL losing?!",1.25,1.07,.12,[2.4,2.6],[.95,.1],[["STILL LOSING?!",190,W]],None,'boom'),
    ("So what is THAT on the other end?!",1.2,1.05,.15,[1.7,2.5],[0,.8],[["WHAT IS THAT?!",195,P]],None,'rise boom'),
    ("Drop your guess! NOW!",1.2,1.05,.7,[1.25,1.0],[.4,.2],[["WHO'S ON",140,W],["THE OTHER END?",170,P]],"DROP YOUR GUESS",'boom bell')])
